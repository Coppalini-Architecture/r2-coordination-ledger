#!/usr/bin/env python3
"""Replay the SL-0008 ASCII-token implementation receipt.

Usage: python3 receipts/SL-0008-ascii-token-implementation-receipt/replay.py [REPO [COMMIT]]

The subject is checked out in a fresh local clone.  The receipt covers the
ordinary regression suite, the ledger verifier, and the p01 Arabic-Indic
`Corrects:` probe.  Standard library only.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


sys.dont_write_bytecode = True


def run(root: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        args,
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "LC_ALL": "C"},
    )
    if check and result.returncode:
        raise RuntimeError("command failed: " + " ".join(args) + "\n" + result.stdout + result.stderr)
    return result


def main() -> int:
    repo = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[2]).resolve()
    ref = sys.argv[2] if len(sys.argv) > 2 else "HEAD"
    resolved = run(repo, "git", "rev-parse", "--verify", ref + "^{commit}", check=False)
    if resolved.returncode:
        print("MISSING CARRIER " + ref)
        return 3
    commit = resolved.stdout.strip()

    with tempfile.TemporaryDirectory() as holder:
        work = Path(holder) / "carrier"
        run(repo, "git", "clone", "--quiet", "--no-local", str(repo), str(work))
        run(work, "git", "checkout", "--quiet", commit)

        suite = run(work, sys.executable, "tools/test_verify_ledger.py")
        ledger = run(work, sys.executable, "tools/verify_ledger.py")

        target = work / "ledger/SL-0001-bootstrap.md"
        marker = b"\n---\n"
        source = target.read_bytes()
        if marker not in source:
            raise RuntimeError("p01 fixture has no field-block terminator")
        target.write_bytes(source.replace(marker, b"\nCorrects: SL-\xd9\xa0\xd9\xa0\xd9\xa0\xd9\xa1\n---\n", 1))
        p01 = run(work, sys.executable, "tools/verify_ledger.py", check=False)
        expected = "LEDGER FAIL ledger/SL-0001-bootstrap.md: Corrects requires SL-NNNN"
        if p01.returncode == 0 or p01.stderr.strip() != expected:
            raise RuntimeError("p01 mismatch: " + repr((p01.returncode, p01.stdout, p01.stderr)))

    lines = [line for line in ledger.stdout.splitlines() if line]
    print("SL-0008 replay")
    print("suite: " + suite.stdout.strip())
    for line in lines:
        print("ledger: " + line)
    print("p01: exit " + str(p01.returncode))
    print("p01: " + p01.stderr.strip())
    print("RESULT PASS")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError, shutil.Error) as exc:
        print("REPLAY FAIL " + str(exc), file=sys.stderr)
        raise SystemExit(1)
