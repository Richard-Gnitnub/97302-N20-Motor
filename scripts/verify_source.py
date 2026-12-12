"""Verify the imported P03 inventory and optionally recheck the original ZIP."""

import hashlib
from pathlib import PurePosixPath
import re
from zipfile import ZipFile


def sha256(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def identity(path):
    return {"bytes": path.stat().st_size, "sha256": sha256(path)}


def verify_source(source, manifest, archive_path):
    rows = manifest["files"]
    expected = {}
    for row in rows:
        name = row["path"]
        path = PurePosixPath(name)
        if (not name or path.is_absolute() or ".." in path.parts or path.as_posix() != name
                or name in expected or not re.fullmatch(r"[0-9a-f]{64}", row["sha256"])):
            raise ValueError(f"Invalid P03 manifest entry {name!r}")
        expected[name] = {"bytes": row["bytes"], "sha256": row["sha256"]}

    if source.is_symlink() or not source.is_dir() or not expected:
        raise ValueError("Expected a populated P03 source inventory and directory")
    files = {path.relative_to(source).as_posix(): path for path in source.rglob("*")
             if path.is_file() or path.is_symlink()}
    errors = [f"Missing P03 source {name}" for name in sorted(expected.keys() - files.keys())]
    errors.extend(f"Unexpected P03 source {name}" for name in sorted(files.keys() - expected.keys()))
    actual = {}
    for name in sorted(expected.keys() & files.keys()):
        path = files[name]
        if path.is_symlink():
            errors.append(f"P03 source is a symlink: {name}")
            continue
        actual[name] = identity(path)
        if actual[name] != expected[name]:
            errors.append(f"Size or SHA-256 mismatch: {name}")

    archive = manifest["archive"]
    archive_identity = {"bytes": archive["bytes"], "sha256": archive["sha256"]}
    checked_archive = None
    if archive_path is not None:
        checked_archive = identity(archive_path)
        if checked_archive != archive_identity:
            errors.append("Original ZIP differs from the archive identity in the P03 manifest")
        with ZipFile(archive_path) as delivery:
            members = [member for member in delivery.infolist() if not member.is_dir()]
            if len(members) != len(expected) or {member.filename for member in members} != expected.keys():
                errors.append("Original ZIP member inventory differs from the P03 manifest")
            for member in members:
                with delivery.open(member) as handle:
                    archive_file = {"bytes": member.file_size, "sha256": hashlib.file_digest(handle, "sha256").hexdigest()}
                if archive_file != expected.get(member.filename):
                    errors.append(f"Original ZIP member size or SHA-256 mismatch: {member.filename}")

    return {
        "status": "FAIL" if errors else "PASS",
        "archive_identity_recorded": archive_identity,
        "archive_identity_checked": checked_archive,
        "files_checked": len(actual),
        "files": actual,
        "errors": errors,
    }
