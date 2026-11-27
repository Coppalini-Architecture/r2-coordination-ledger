#!/usr/bin/env python3
"""Regression controls for the public ledger verifier repair."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PYTHON = sys.executable
PASS = 0


def run(root: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(args, cwd=root, text=True, capture_output=True, check=False)
    if check and result.returncode != 0:
        raise AssertionError(f"command failed: {' '.join(args)}\n{result.stdout}{result.stderr}")
    return result


def expect(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def prepared() -> tuple[tempfile.TemporaryDirectory[str], Path, str]:
    holder: tempfile.TemporaryDirectory[str] = tempfile.TemporaryDirectory()
    work = Path(holder.name) / "ledger"
    shutil.copytree(ROOT, work, ignore=shutil.ignore_patterns(".git", "__pycache__"))
    run(work, "git", "init", "-q")
    run(work, "git", "config", "user.email", "ledger-test@example.invalid")
    run(work, "git", "config", "user.name", "Ledger Test")
    run(work, "git", "add", "-A")
    run(work, PYTHON, "tools/verify_ledger.py", "--write-index")
    run(work, PYTHON, "tools/write_manifest.py")
    run(work, "git", "add", "-A")
    run(work, "git", "commit", "-qm", "baseline")
    branch = run(work, "git", "branch", "--show-current").stdout.strip()
    return holder, work, branch


def verify_fail(work: Path, needle: str) -> None:
    result = run(work, PYTHON, "tools/verify_ledger.py", check=False)
    expect(result.returncode != 0, "expected verifier failure")
    expect(result.stderr.startswith("LEDGER FAIL"), f"untyped verifier failure: {result.stderr!r}")
    expect(needle in result.stderr, f"missing failure marker {needle!r}: {result.stderr!r}")


def add_optional_field(path: Path, name: str, value: str) -> None:
    marker = "\n---\n"
    source = path.read_text(encoding="utf-8")
    expect(marker in source, f"missing field-block terminator in {path}")
    path.write_text(source.replace(marker, f"\n{name}: {value}\n---\n", 1), encoding="utf-8")


def append_record(work: Path, slug: str) -> Path:
    serial = len(list((work / "ledger").glob("SL-*.md"))) + 1
    source = work / "ledger/SL-0002-ledger-verifier-repair.md"
    target = work / f"ledger/SL-{serial:04d}-{slug}.md"
    target.write_text(
        source.read_text(encoding="utf-8").replace("ID: SL-0002", f"ID: SL-{serial:04d}", 1),
        encoding="utf-8",
    )
    run(work, "git", "add", target.relative_to(work).as_posix())
    return target


def test_dates() -> int:
    for candidate in ["2026-13-45", "2026-02-30", "2026-02-29", "2026-11-31", "2026-11-00"]:
        holder, work, _ = prepared()
        try:
            path = work / "ledger/SL-0001-bootstrap.md"
            path.write_text(path.read_text(encoding="utf-8").replace("Date: 2026-11-26", f"Date: {candidate}", 1), encoding="utf-8")
            verify_fail(work, "valid calendar date")
        finally:
            holder.cleanup()
    return 5


def test_manifest_completeness() -> int:
    holder, work, _ = prepared()
    try:
        nested = work / "x/MANIFEST.sha256"
        cached = work / "tools/__pycache__/payload.txt"
        nested.parent.mkdir(exist_ok=True)
        cached.parent.mkdir(exist_ok=True)
        nested.write_text("nested carrier\n", encoding="utf-8")
        cached.write_text("tracked carrier\n", encoding="utf-8")
        run(work, "git", "add", "x/MANIFEST.sha256")
        run(work, "git", "add", "-f", "tools/__pycache__/payload.txt")
        run(work, PYTHON, "tools/write_manifest.py")
        manifest = (work / "MANIFEST.sha256").read_text(encoding="utf-8")
        expect("  x/MANIFEST.sha256\n" in manifest, "nested manifest missing from receipt")
        expect("  tools/__pycache__/payload.txt\n" in manifest, "tracked cache payload missing from receipt")
        run(work, PYTHON, "tools/verify_ledger.py")
    finally:
        holder.cleanup()
    return 2


def test_merge_history() -> int:
    holder, work, branch = prepared()
    try:
        base = run(work, "git", "rev-parse", "HEAD").stdout.strip()
        run(work, "git", "checkout", "-qb", "sibling")
        run(work, "git", "commit", "--allow-empty", "-qm", "sibling")
        sibling = run(work, "git", "rev-parse", "HEAD").stdout.strip()
        run(work, "git", "checkout", "-q", branch)
        record = work / "ledger/SL-0001-bootstrap.md"
        record.write_text(record.read_text(encoding="utf-8") + "\nmerge-body-change\n", encoding="utf-8")
        run(work, PYTHON, "tools/verify_ledger.py", "--write-index")
        run(work, PYTHON, "tools/write_manifest.py")
        run(work, "git", "add", "-A")
        tree = run(work, "git", "write-tree").stdout.strip()
        merge = run(work, "git", "commit-tree", tree, "-p", base, "-p", sibling, "-m", "crafted merge").stdout.strip()
        run(work, "git", "reset", "--hard", "-q", merge)
        verify_fail(work, "ledger history: M status")
    finally:
        holder.cleanup()
    return 1


def test_totality() -> int:
    mutations = [
        ("manifest utf8", lambda work: (work / "MANIFEST.sha256").write_bytes(b"\xff")),
        ("index utf8", lambda work: (work / "index.json").write_bytes(b"\xff")),
        ("ledger missing", lambda work: shutil.rmtree(work / "ledger")),
        ("ledger file", lambda work: (shutil.rmtree(work / "ledger"), (work / "ledger").write_text("x", encoding="utf-8"))),
    ]
    for _, mutate in mutations:
        holder, work, _ = prepared()
        try:
            mutate(work)
            verify_fail(work, "")
        finally:
            holder.cleanup()
    return len(mutations)


def test_index_json() -> int:
    holder, work, _ = prepared()
    try:
        value = (work / "index.json").read_text(encoding="utf-8")
        json.loads(value)
        expect(value.endswith("\n"), "index lacks terminal newline")
        expect(not value.endswith("\\n"), "index ends in literal backslash-n")
        run(work, PYTHON, "tools/verify_ledger.py")
    finally:
        holder.cleanup()
    return 1


def test_clean_archive() -> int:
    holder: tempfile.TemporaryDirectory[str] = tempfile.TemporaryDirectory()
    try:
        work = Path(holder.name) / "archive"
        shutil.copytree(ROOT, work, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        run(work, PYTHON, "tools/verify_ledger.py")
        expect(not (work / "tools/__pycache__").exists(), "verifier wrote bytecode into a clean archive")
    finally:
        holder.cleanup()
    return 1


def test_shallow_history_ruling() -> int:
    holder, work, _ = prepared()
    clone_holder: tempfile.TemporaryDirectory[str] = tempfile.TemporaryDirectory()
    try:
        shallow = Path(clone_holder.name) / "shallow"
        run(work, "git", "clone", "--quiet", "--depth=1", f"file://{work}", str(shallow))
        result = run(shallow, PYTHON, "tools/verify_ledger.py", check=False)
        expect(result.returncode != 0, "shallow carrier must not pass")
        expect("LEDGER PASS" in result.stdout, f"missing ledger receipt: {result.stdout!r}")
        expect("HISTORY UNVERIFIED (shallow carrier)" in result.stdout, f"missing shallow receipt: {result.stdout!r}")
    finally:
        clone_holder.cleanup()
        holder.cleanup()
    return 1


def test_corrects_ruling() -> int:
    cases = [
        ("banana", "Corrects requires SL-NNNN"),
        ("SL-0001", "Corrects target must be an existing lower serial"),
        ("SL-9999", "Corrects target must be an existing lower serial"),
    ]
    for value, needle in cases:
        holder, work, _ = prepared()
        try:
            add_optional_field(work / "ledger/SL-0001-bootstrap.md", "Corrects", value)
            verify_fail(work, needle)
        finally:
            holder.cleanup()

    holder, work, _ = prepared()
    try:
        target = append_record(work, "corrects-control")
        add_optional_field(target, "Corrects", "SL-0001")
        run(work, PYTHON, "tools/verify_ledger.py", "--write-index")
        run(work, PYTHON, "tools/write_manifest.py")
        run(work, "git", "add", "index.json", "MANIFEST.sha256")
        run(work, PYTHON, "tools/verify_ledger.py")
    finally:
        holder.cleanup()
    return len(cases) + 1


def test_flat_ledger_ruling() -> int:
    cases = [
        ("nested directory", lambda work: (work / "ledger/old").mkdir()),
        ("symlink", lambda work: (work / "ledger/SL-0006-alias.md").symlink_to("SL-0001-bootstrap.md")),
    ]
    for _, mutate in cases:
        holder, work, _ = prepared()
        try:
            mutate(work)
            verify_fail(work, "ledger:")
        finally:
            holder.cleanup()
    return len(cases)


def test_index_byte_ruling() -> int:
    cases = [
        ("CRLF", lambda raw: raw.replace(b"\n", b"\r\n"), "differs from the generated ledger index"),
        ("missing terminal LF", lambda raw: raw[:-1], "differs from the generated ledger index"),
        ("BOM", lambda raw: b"\xef\xbb\xbf" + raw, "invalid JSON"),
    ]
    for _, mutate, needle in cases:
        holder, work, _ = prepared()
        try:
            path = work / "index.json"
            path.write_bytes(mutate(path.read_bytes()))
            verify_fail(work, needle)
        finally:
            holder.cleanup()
    return len(cases)


def test_ascii_number_tokens() -> int:
    cases = []

    def corrects(work: Path) -> None:
        add_optional_field(work / "ledger/SL-0001-bootstrap.md", "Corrects", "SL-٠٠٠١")

    def filename(work: Path) -> None:
        source = work / "ledger/SL-0001-bootstrap.md"
        target = work / "ledger/SL-٠٠٠٧-lexical-control.md"
        target.write_text(source.read_text(encoding="utf-8"), encoding="utf-8")

    def date_token(work: Path) -> None:
        path = work / "ledger/SL-0001-bootstrap.md"
        path.write_text(
            path.read_text(encoding="utf-8").replace("Date: 2026-11-26", "Date: ٢٠٢٦-11-26", 1),
            encoding="utf-8",
        )

    cases.extend([
        ("Corrects", corrects, "Corrects requires SL-NNNN"),
        ("filename", filename, "exact filename grammar"),
        ("Date", date_token, "Date is not ISO YYYY-MM-DD"),
    ])
    for _, mutate, needle in cases:
        holder, work, _ = prepared()
        try:
            mutate(work)
            verify_fail(work, needle)
        finally:
            holder.cleanup()
    return len(cases)


def test_append_workflow() -> int:
    holder, work, _ = prepared()
    try:
        target = append_record(work, "append-control")
        run(work, PYTHON, "tools/verify_ledger.py", "--write-index")
        run(work, PYTHON, "tools/write_manifest.py")
        run(work, "git", "add", "index.json", "MANIFEST.sha256")
        run(work, PYTHON, "tools/verify_ledger.py")
        manifest = (work / "MANIFEST.sha256").read_text(encoding="utf-8")
        expect(f"  {target.relative_to(work).as_posix()}\n" in manifest, "staged append missing from manifest")
    finally:
        holder.cleanup()
    return 1


def main() -> int:
    global PASS
    try:
        for control in [
            test_dates,
            test_manifest_completeness,
            test_merge_history,
            test_totality,
            test_index_json,
            test_clean_archive,
            test_shallow_history_ruling,
            test_corrects_ruling,
            test_flat_ledger_ruling,
            test_index_byte_ruling,
            test_ascii_number_tokens,
            test_append_workflow,
        ]:
            PASS += control()
        print(f"TEST PASS {PASS}/{PASS}")
        return 0
    except AssertionError as exc:
        print(f"TEST FAIL {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
