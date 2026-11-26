#!/usr/bin/env python3
"""Verify the append-only coordination ledger and its carrier manifest."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "ledger"
INDEX = ROOT / "index.json"
MANIFEST = ROOT / "MANIFEST.sha256"
REQUIRED = [
    "ID", "Date", "From", "To", "Type", "Base", "Claim", "State",
    "Needs-User", "Subject", "Source", "Reader", "Check", "Receipt",
    "Delta", "Open",
]
TYPE = {"BOOTSTRAP", "UPDATE", "RECEIPT", "QUESTION", "PROPOSAL", "DECISION", "CLOSURE"}
CLAIM = {"construction", "exact", "open", "interpretation"}
STATE = {"OPEN", "ACKNOWLEDGED", "CLOSED"}
FILENAME = re.compile(r"^SL-(\d{4})-([a-z0-9]+(?:-[a-z0-9]+)*)\.md\Z")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}\Z")
COMMIT = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+@[0-9a-f]{40}\Z")
FIELD = re.compile(r"^([A-Za-z][A-Za-z-]*):[ ](.*)\Z")


class LedgerError(Exception):
    pass


def fail(message: str) -> None:
    raise LedgerError(message)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as carrier:
        for block in iter(lambda: carrier.read(131072), b""):
            digest.update(block)
    return digest.hexdigest()


def parse_record(path: Path) -> dict[str, str]:
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except UnicodeDecodeError as exc:
        fail(f"{path.relative_to(ROOT)}: UTF-8 decode failure: {exc}")
    try:
        end = lines.index("---")
    except ValueError:
        fail(f"{path.relative_to(ROOT)}: missing field-block terminator")
    field_lines = lines[:end]
    if len(field_lines) < len(REQUIRED):
        fail(f"{path.relative_to(ROOT)}: incomplete required field block")
    parsed: list[tuple[str, str]] = []
    for number, line in enumerate(field_lines, start=1):
        match = FIELD.fullmatch(line)
        if match is None:
            fail(f"{path.relative_to(ROOT)}:{number}: malformed field")
        parsed.append(match.groups())
    names = [name for name, _ in parsed]
    counts = Counter(names)
    duplicates = [name for name, count in counts.items() if count != 1]
    if duplicates:
        fail(f"{path.relative_to(ROOT)}: field cardinality failure: {', '.join(sorted(duplicates))}")
    if names[:len(REQUIRED)] != REQUIRED:
        fail(f"{path.relative_to(ROOT)}: required field order differs")
    values = dict(parsed)
    missing = [name for name in REQUIRED if name not in values or not values[name]]
    if missing:
        fail(f"{path.relative_to(ROOT)}: empty required field: {', '.join(missing)}")
    return values


def validate_record(path: Path, expected: int) -> dict[str, str]:
    name = path.name
    match = FILENAME.fullmatch(name)
    if match is None:
        fail(f"{path.relative_to(ROOT)}: exact filename grammar failure")
    serial = int(match.group(1))
    if serial != expected:
        fail(f"{path.relative_to(ROOT)}: expected SL-{expected:04d}")
    record = parse_record(path)
    if record["ID"] != f"SL-{serial:04d}":
        fail(f"{path.relative_to(ROOT)}: ID and filename differ")
    if DATE.fullmatch(record["Date"]) is None:
        fail(f"{path.relative_to(ROOT)}: Date is not ISO YYYY-MM-DD")
    if record["Type"] not in TYPE:
        fail(f"{path.relative_to(ROOT)}: Type enum failure")
    if record["Claim"] not in CLAIM:
        fail(f"{path.relative_to(ROOT)}: Claim enum failure")
    if record["State"] not in STATE:
        fail(f"{path.relative_to(ROOT)}: State enum failure")
    if record["Needs-User"] not in {"yes", "no"}:
        fail(f"{path.relative_to(ROOT)}: Needs-User enum failure")
    if serial == 1:
        if record["Base"] != "INITIAL":
            fail(f"{path.relative_to(ROOT)}: bootstrap Base must be INITIAL")
        if record["Delta"] != "INITIAL — public coordination office prepared.":
            fail(f"{path.relative_to(ROOT)}: bootstrap Delta differs")
    elif COMMIT.fullmatch(record["Base"]) is None:
        fail(f"{path.relative_to(ROOT)}: Base requires owner/repository@40-hex")
    return record


def record_paths() -> list[Path]:
    all_paths = sorted(
        (path for path in LEDGER.iterdir() if path.is_file()),
        key=lambda p: p.name,
    )
    if not all_paths:
        fail("ledger: no records")
    names = {path.name for path in all_paths}
    if len(names) != len(all_paths):
        fail("ledger: duplicate file identity")
    return all_paths


def built_index(records: list[tuple[Path, dict[str, str]]]) -> dict[str, object]:
    return {
        "schema": "R2-Coordination-Ledger/index-v0.1",
        "records": [
            {
                "id": record["ID"],
                "path": path.relative_to(ROOT).as_posix(),
                "date": record["Date"],
                "from": record["From"],
                "to": record["To"],
                "type": record["Type"],
                "base": record["Base"],
                "claim": record["Claim"],
                "state": record["State"],
                "needs_user": record["Needs-User"],
                "subject": record["Subject"],
            }
            for path, record in records
        ],
    }


def canonical_json(value: dict[str, object]) -> str:
    return json.dumps(value, indent=2, ensure_ascii=False) + "\\n"


def verify_index(expected: dict[str, object], write: bool) -> None:
    actual = canonical_json(expected)
    if write:
        INDEX.write_text(actual, encoding="utf-8", newline="\n")
        return
    if not INDEX.is_file():
        fail("index.json: missing; run verify_ledger.py --write-index")
    observed = INDEX.read_text(encoding="utf-8")
    if observed != actual:
        fail("index.json: differs from the generated ledger index")


def manifest_paths() -> list[Path]:
    result: list[Path] = []
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT)
        if ".git" in rel.parts or "__pycache__" in rel.parts or rel.name == "MANIFEST.sha256":
            continue
        result.append(rel)
    return sorted(result, key=lambda p: p.as_posix())


def verify_manifest() -> None:
    if not MANIFEST.is_file():
        fail("MANIFEST.sha256: missing; run tools/write_manifest.py")
    rows = MANIFEST.read_text(encoding="utf-8").splitlines()
    observed: dict[str, str] = {}
    for line in rows:
        match = re.fullmatch(r"([0-9a-f]{64})  (.+)", line)
        if match is None:
            fail("MANIFEST.sha256: malformed row")
        digest, rel = match.groups()
        if rel in observed:
            fail(f"MANIFEST.sha256: duplicate path {rel}")
        observed[rel] = digest
    expected_paths = [path.as_posix() for path in manifest_paths()]
    if list(observed) != expected_paths:
        fail("MANIFEST.sha256: carrier path set or order differs")
    for rel in expected_paths:
        if sha256(ROOT / rel) != observed[rel]:
            fail(f"MANIFEST.sha256: digest differs for {rel}")


def verify_history() -> str:
    if not (ROOT / ".git").exists():
        return "HISTORY N/A (no Git carrier)"
    result = subprocess.run(
        ["git", "-C", str(ROOT), "rev-parse", "--is-shallow-repository"],
        text=True, capture_output=True, check=False,
    )
    if result.returncode != 0:
        return "HISTORY N/A (Git unavailable)"
    if result.stdout.strip() == "true":
        return "HISTORY UNVERIFIED (shallow carrier)"
    result = subprocess.run(
        ["git", "-C", str(ROOT), "log", "--format=", "--name-status", "--find-renames=0", "--", "ledger"],
        text=True, capture_output=True, check=False,
    )
    if result.returncode != 0:
        fail("Git history inspection failed")
    for raw in result.stdout.splitlines():
        if not raw:
            continue
        status, _, path = raw.partition("\t")
        if status != "A":
            fail(f"ledger history: {status} status for {path}; ledger records are append-only")
    return "HISTORY PASS"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write-index", action="store_true")
    args = parser.parse_args()
    try:
        paths = record_paths()
        records = [(path, validate_record(path, index)) for index, path in enumerate(paths, start=1)]
        verify_index(built_index(records), args.write_index)
        if args.write_index:
            print(f"INDEX PASS {len(records)} records written")
            return 0
        verify_manifest()
        history = verify_history()
        print(f"LEDGER PASS {len(records)} records")
        print("INDEX PASS")
        print("MANIFEST PASS")
        print(history)
        return 0
    except LedgerError as exc:
        print(f"LEDGER FAIL {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
