#!/usr/bin/env python3
"""Independent replay of the ASCII-token implementation (SL-0007, SL-0008) at a pinned carrier commit.

Usage: python3 receipts/SL-0009-independent-replay/replay.py [REPO [COMMIT]]
REPO is a Git clone with full history (default: the repository containing this file); COMMIT defaults to HEAD and should be a full SHA.
Measurements, each in a fresh temporary clone checked out at COMMIT:
  1. the suite twice, the ledger verifier, the SL-0004 matrix summary and the SL-0005 probe p01;
  2. whether tools/verify_ledger.py at COMMIT equals the SL-0006 Option B rewrite of tools/verify_ledger.py at the SL-0006 Base;
  3. whether the SL-0008 Check command reproduces its stored RESULTS.txt with the ref HEAD and with the pinned SHA, at COMMIT and after one added record.
Standard library only; no bytecode is written."""
from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
BASE = "cb52445998991aa23e76fc32818e3641e8a02918"
ENV = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "LC_ALL": "C", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull,
       "GIT_AUTHOR_DATE": "2026-11-27T00:00:00+0000", "GIT_COMMITTER_DATE": "2026-11-27T00:00:00+0000", "PYTHONDONTWRITEBYTECODE": "1"}


def run(root, *args, check=True):
    return subprocess.run(args, cwd=root, env=dict(ENV, HOME=str(root)), capture_output=True, text=True, check=check)


def git(root, *args):
    return run(root, "git", "-c", "user.name=replay", "-c", "user.email=replay@example.invalid", "-c", "commit.gpgsign=false", "-c", "safe.directory=*", *args)


def last(result):
    lines = (result.stdout or result.stderr).strip().splitlines()
    return lines[-1] if lines else ""


def main() -> int:
    repo = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[2]).resolve()
    ref = sys.argv[2] if len(sys.argv) > 2 else "HEAD"
    r = subprocess.run(["git", "-C", str(repo), "rev-parse", "--verify", ref + "^{commit}"], capture_output=True, text=True)
    if r.returncode != 0:
        print("MISSING CARRIER " + ref); return 3
    commit = r.stdout.strip()
    out = [f"SL-0009 independent replay at {commit}", ""]
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "w"
        run(tmp, "git", "clone", "--quiet", "-c", "advice.detachedHead=false", f"file://{repo}", str(work))
        git(work, "checkout", "--quiet", commit)
        s1, s2 = (run(work, sys.executable, "tools/test_verify_ledger.py", check=False) for _ in range(2))
        out.append(f"suite run 1: {last(s1)}")
        out.append(f"suite run 2: {last(s2)}")
        out.append(f"suite runs identical: {'yes' if (s1.stdout, s1.returncode) == (s2.stdout, s2.returncode) else 'no'}")
        v = run(work, sys.executable, "tools/verify_ledger.py", check=False)
        out += ["verifier: " + l for l in v.stdout.splitlines()]
        m = run(work, sys.executable, "receipts/SL-0004-acceptance-matrix/matrix.py", str(work), commit, check=False)
        out.append(f"matrix: {last(m)}")
        p = run(work, sys.executable, "receipts/SL-0005-implementation-receipt/probes.py", str(work), commit, check=False).stdout.split("\n\n")
        for block in p:
            if "p01_corrects_arabic_indic_digits" in block:
                out += ["p01: " + l for l in block.strip().splitlines()[2:] if l.startswith(("exit", "err"))]
        # 2. verifier equals the Option B rewrite of the SL-0006 base
        spec = importlib.util.spec_from_file_location("option_b", work / "receipts/SL-0006-lexical-rule/option_b.py")
        ob = importlib.util.module_from_spec(spec); spec.loader.exec_module(ob)
        text = git(work, "show", f"{BASE}:tools/verify_ledger.py").stdout
        for old, new in ob.REWRITES:
            assert text.count(old) == 1, old
            text = text.replace(old, new)
        public = git(work, "show", f"{commit}:tools/verify_ledger.py").stdout
        out.append(f"verifier equals Option B rewrite of {BASE[:7]}: {'yes' if text == public else 'no'}")
        remaining = [l for l in public.splitlines() if "\\d" in l]
        out.append(f"remaining \\d patterns in tools/verify_ledger.py: {len(remaining)}")
        # 3. SL-0008 Check command
        stored = (work / "receipts/SL-0008-ascii-token-implementation-receipt/RESULTS.txt").read_text(encoding="utf-8")
        replay8 = "receipts/SL-0008-ascii-token-implementation-receipt/replay.py"

        def check(target):
            got = run(work, sys.executable, replay8, ".", target, check=False).stdout
            return "reproduces" if got == stored else "differs"

        out.append(f"SL-0008 Check at the carrier, ref HEAD: {check('HEAD')}")
        out.append(f"SL-0008 Check at the carrier, ref {commit[:7]}: {check(commit)}")
        source = next((work / "ledger").glob("SL-0006-*.md")).read_text(encoding="utf-8")
        serial = len(list((work / "ledger").glob("SL-*.md"))) + 1
        record = work / f"ledger/SL-{serial:04d}-drift.md"
        record.write_text(source.replace("ID: SL-0006", f"ID: SL-{serial:04d}", 1), encoding="utf-8")
        git(work, "add", "-A", "-f")
        run(work, sys.executable, "tools/verify_ledger.py", "--write-index"); run(work, sys.executable, "tools/write_manifest.py")
        git(work, "add", "-A", "-f"); git(work, "commit", "--quiet", "-m", "one added record")
        out.append(f"after one added record, SL-0008 Check with ref HEAD: {check('HEAD')}")
        out.append(f"after one added record, SL-0008 Check with ref {commit[:7]}: {check(commit)}")
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
