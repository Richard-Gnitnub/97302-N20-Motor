"""Run the P03 and R01 regressions and retain evidence for the exact checkout."""

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import sys

from verify_manufacturing import verify_manufacturing
from verify_source import sha256, verify_source


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "sources/P03"
MANIFEST = ROOT / "sources/P03-manifest.json"
ASSEMBLY = SOURCE / "97302_N20_Bogie_A_P03.FCStd"
MANUFACTURING = ROOT / "baselines/P03/manufacturing.json"
REPORTS = (
    "source.json", "cad.json", "cad.log", "manufacturing.json", "traceability.json",
    "r01.json", "r01.log", "regression.json",
)


def git(*arguments):
    return subprocess.check_output(["git", *arguments], cwd=ROOT, text=True).strip()


def read_json(path):
    return json.loads(path.read_text())


def write_report(path, result, commit):
    path.write_text(json.dumps({"tested_commit": commit, **result}, indent=2) + "\n")


def report_check(action):
    try:
        return action()
    except Exception as error:
        return {"status": "FAIL", "errors": [f"{type(error).__name__}: {error}"]}


def verify_cad(report_directory):
    report = report_directory / "cad.json"
    log = report_directory / "cad.log"
    try:
        with log.open("w") as output:
            process = subprocess.run(
                ["bash", "scripts/freecad_runtime.sh", "scripts/verify_cad.py", str(ASSEMBLY), str(report)],
                cwd=ROOT, stdout=output, stderr=subprocess.STDOUT, timeout=300,
            )
    except subprocess.TimeoutExpired:
        return {"status": "FAIL", "error": "Native FreeCAD check timed out", "log": log.name}
    result = read_json(report) if report.is_file() else {"error": "FreeCAD produced no CAD report"}
    if process.returncode != 0 or result.get("status") != "PASS":
        result["status"] = "FAIL"
        print(log.read_text()[-3000:], file=sys.stderr, end="")
    return {**result, "return_code": process.returncode, "log": log.name}


def verify_traceability(cad, manufacturing):
    names = cad.get("reopen", {}).get("solid_counts", {})
    exports = manufacturing.get("stl_exports", {})
    relations = {name: export["native_object"] for name, export in exports.items()}
    unresolved = sorted(name for name, object_name in relations.items() if names.get(object_name, 0) == 0)
    passed = cad["status"] == manufacturing["status"] == "PASS" and bool(relations) and not unresolved
    return {
        "status": "PASS" if passed else "FAIL",
        "interface_requirements": "docs/P03_TRACEABILITY.md",
        "exports_and_native_objects": relations,
        "exports_missing_native_solids": unresolved,
    }


def verify_r01(report_directory):
    report = report_directory / "r01.json"
    log = report_directory / "r01.log"
    with log.open("w") as output:
        process = subprocess.run(
            ["bash", "scripts/verify_r01_offline.sh", str(ROOT), str(report)],
            cwd=ROOT, stdout=output, stderr=subprocess.STDOUT, timeout=300,
        )
    result = read_json(report) if report.is_file() else {"error": "Offline verifier produced no R01 report"}
    if process.returncode != 0 or result.get("status") != "PASS":
        result["status"] = "FAIL"
        print(f"R01 verification failed. See {log.name} and {report.name}.", file=sys.stderr)
    return {**result, "return_code": process.returncode, "log": log.name}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output_directory", type=Path)
    parser.add_argument("--archive", type=Path, help="Also verify the original P03 ZIP against the manifest")
    args = parser.parse_args()
    if sys.implementation.name != "cpython" or sys.version_info[:3] != (3, 12, 3):
        parser.error("Run the regression with CPython 3.12.3")
    directory = args.output_directory.resolve()
    directory.mkdir(parents=True, exist_ok=True)
    if any((directory / name).exists() for name in REPORTS):
        parser.error("Use a directory without results from a previous regression")
    commit = git("rev-parse", "HEAD")
    checkout = {
        "commit": commit,
        "tree": git("rev-parse", "HEAD^{tree}"),
        "expected_commit": os.environ.get("TESTED_COMMIT", os.environ.get("GITHUB_SHA", commit)),
        "clean_at_start": not git("status", "--porcelain", "--untracked-files=all"),
    }
    manifest = read_json(MANIFEST)
    summary = {
        "baseline": manifest["baseline"],
        "manifest_sha256": sha256(MANIFEST),
        "checkout": checkout,
        "started_utc": datetime.now(timezone.utc).isoformat(),
        "python": sys.version.split()[0],
        "github_run_id": os.environ.get("GITHUB_RUN_ID"),
        "github_run_attempt": os.environ.get("GITHUB_RUN_ATTEMPT"),
        "physical_evidence": "docs/P03_TRACEABILITY.md#physical-evidence",
        "checks": {},
    }
    source = report_check(lambda: verify_source(SOURCE, manifest, args.archive))
    if source["status"] == "PASS":
        cad = report_check(lambda: verify_cad(directory))
    else:
        cad = {"status": "BLOCKED", "error": "P03 source integrity failed before native loading"}
    manufacturing = report_check(lambda: verify_manufacturing(SOURCE, read_json(MANUFACTURING)))
    traceability = verify_traceability(cad, manufacturing)
    r01 = report_check(lambda: verify_r01(directory))
    for name, result in {"source": source, "cad": cad, "manufacturing": manufacturing,
                         "traceability": traceability, "r01": r01}.items():
        path = directory / f"{name}.json"
        write_report(path, result, commit)
        summary["checks"][name] = {"status": result["status"], "report": path.name}
        print(f"{name}: {result['status']}")

    checkout["clean_at_end"] = not git("status", "--porcelain", "--untracked-files=all")
    checkout["commit_unchanged"] = git("rev-parse", "HEAD") == commit
    exact_checkout = (checkout["clean_at_start"] and checkout["clean_at_end"]
                      and checkout["commit_unchanged"] and commit == checkout["expected_commit"])
    passed = exact_checkout and all(check["status"] == "PASS" for check in summary["checks"].values())
    summary["status"] = "PASS" if passed else "FAIL"
    write_report(directory / "regression.json", summary, commit)
    if not exact_checkout:
        print("The checkout did not remain clean at the expected commit", file=sys.stderr)
    print(f"n20-bogie-regression {summary['status']} for {commit}")
    return int(not passed)


if __name__ == "__main__":
    raise SystemExit(main())
