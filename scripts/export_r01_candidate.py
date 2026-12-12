"""Export only the inert model inputs from an exact prospective merge."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess


MODEL_PATHS = (
    "development/bogie/Bogie_Assembly_R01.FCStd",
    "development/wheelset/Wheelset_R01_Concept.FCStd",
)
P03_PATHS = ("sources/P03", "sources/P03-manifest.json")
MAX_MODEL_BYTES = 16 * 1024 * 1024


def git(*args):
    return subprocess.check_output(["git", *args])


def export(base, head, merge, destination):
    if any(not re.fullmatch(r"[0-9a-f]{40}", oid) for oid in (base, head, merge)):
        raise ValueError("Expected full Git commit IDs")
    policy = git("rev-parse", "HEAD").decode().strip()
    if policy != base:
        raise ValueError("Policy checkout must match the base of the proposed merge")
    if git("show", "-s", "--format=%P", merge).decode().split() != [base, head]:
        raise ValueError("Prospective merge parents differ from the current pull request")
    if git("ls-tree", base, "--", *P03_PATHS) != git("ls-tree", merge, "--", *P03_PATHS):
        raise ValueError("Prospective merge changes the preserved P03 candidate baseline")

    files = []
    blobs = []
    for path in MODEL_PATHS:
        entry = git("ls-tree", merge, "--", path).decode().strip()
        match = re.fullmatch(r"100644 blob ([0-9a-f]{40})\t" + re.escape(path), entry)
        if not match:
            raise ValueError(f"Expected a regular model file: {path}")
        oid = match.group(1)
        size = int(git("cat-file", "-s", oid))
        if not 0 < size <= MAX_MODEL_BYTES:
            raise ValueError(f"Model file is outside the allowed size range: {path}")
        data = git("cat-file", "blob", oid)
        blobs.append((path, data))
        files.append({"path": path, "blob": oid, "bytes": size, "sha256": hashlib.sha256(data).hexdigest()})

    destination.mkdir()
    for path, data in blobs:
        target = destination / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)

    changes = git("diff", "--name-only", "--no-renames", "-z", base, merge, "--",
                  ".github/workflows", "scripts", "baselines")
    return {
        "policy_commit": policy,
        "base_commit": base,
        "head_commit": head,
        "tested_merge_commit": merge,
        "tested_tree": git("rev-parse", f"{merge}^{{tree}}").decode().strip(),
        "changed_policy_paths": changes.decode(errors="backslashreplace").split("\0")[:-1],
        "files": files,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base")
    parser.add_argument("head")
    parser.add_argument("merge")
    parser.add_argument("destination", type=Path)
    parser.add_argument("receipt", type=Path)
    args = parser.parse_args()
    try:
        receipt = export(args.base, args.head, args.merge, args.destination)
        with args.receipt.open("x", encoding="utf-8") as stream:
            json.dump(receipt, stream, indent=2)
            stream.write("\n")
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Candidate export failed: {error}\n")


if __name__ == "__main__":
    main()
