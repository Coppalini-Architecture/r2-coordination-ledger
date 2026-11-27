#!/usr/bin/env python3
"""Measure Option B of SL-0006 (ASCII-only digits in the three ledger patterns) against a subject commit, without changing the subject.

Usage: python3 receipts/SL-0006-lexical-rule/option_b.py [REPO [COMMIT]]
REPO is a Git clone (default: the repository containing this file); COMMIT defaults to HEAD.
The script extracts the subject tree to a temporary directory, rewrites three patterns in tools/verify_ledger.py (each must occur exactly once), regenerates the manifest, commits, then runs the verifier, the suite, the SL-0004 matrix and the SL-0005 probes against that temporary commit.
The report prints the three rewritten lines, the tree hash of the rewritten tree, and the results. Standard library only."""
from __future__ import annotations

import io
import os
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

REWRITES = [
    ('FILENAME = re.compile(r"^SL-(\\d{4})-', 'FILENAME = re.compile(r"^SL-([0-9]{4})-'),
    ('DATE = re.compile(r"^\\d{4}-\\d{2}-\\d{2}\\Z")', 'DATE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}\\Z")'),
    ('re.fullmatch(r"SL-(\\d{4})", corrects)', 're.fullmatch(r"SL-([0-9]{4})", corrects)'),
]
ENV = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "LC_ALL": "C", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull,
       "GIT_AUTHOR_DATE": "2026-11-27T00:00:00+0000", "GIT_COMMITTER_DATE": "2026-11-27T00:00:00+0000", "PYTHONDONTWRITEBYTECODE": "1"}


def run(root, *args, check=True):
    return subprocess.run(args, cwd=root, env=dict(ENV, HOME=str(root)), capture_output=True, text=True, check=check)


def git(root, *args):
    return run(root, "git", "-c", "user.name=probe", "-c", "user.email=probe@example.invalid", "-c", "commit.gpgsign=false", *args)


def main() -> int:
    repo = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[2]).resolve()
    ref = sys.argv[2] if len(sys.argv) > 2 else "HEAD"
    r = subprocess.run(["git", "-C", str(repo), "rev-parse", "--verify", ref + "^{commit}"], capture_output=True, text=True)
    if r.returncode != 0:
        print("MISSING CARRIER " + ref); return 3
    subject = r.stdout.strip()
    out = [f"SL-0006 option B at {subject}", ""]
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "b"; root.mkdir()
        data = subprocess.run(["git", "-C", str(repo), "archive", subject], capture_output=True, check=True).stdout
        tarfile.open(fileobj=io.BytesIO(data)).extractall(root, filter="data")
        path = root / "tools/verify_ledger.py"
        text = path.read_text(encoding="utf-8")
        for old, new in REWRITES:
            assert text.count(old) == 1, old
            text = text.replace(old, new)
            out.append("rewrite: " + new)
        path.write_text(text, encoding="utf-8")
        git(root, "init", "-q"); git(root, "add", "-A", "-f")
        run(root, sys.executable, "tools/write_manifest.py")
        git(root, "add", "-A", "-f"); git(root, "commit", "-q", "-m", "option b")
        head = git(root, "rev-parse", "HEAD").stdout.strip()
        out.append("tree: " + git(root, "rev-parse", "HEAD^{tree}").stdout.strip())
        out.append("")
        v = run(root, sys.executable, "tools/verify_ledger.py", check=False)
        out.append("verifier exit " + str(v.returncode) + ": " + " | ".join(v.stdout.splitlines()))
        t = run(root, sys.executable, "tools/test_verify_ledger.py", check=False)
        out.append("suite exit " + str(t.returncode) + ": " + (t.stdout.strip().splitlines() or [""])[-1])
        m = run(root, sys.executable, "receipts/SL-0004-acceptance-matrix/matrix.py", str(root), head, check=False)
        out.append("matrix exit " + str(m.returncode) + ": " + m.stdout.strip().splitlines()[-1])
        p = run(root, sys.executable, "receipts/SL-0005-implementation-receipt/probes.py", str(root), head, check=False).stdout.split("\n\n")
        for block in p:
            if "p01_corrects_arabic_indic_digits" in block:
                out += ["probe p01:"] + ["  " + l for l in block.strip().splitlines()[1:]]
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
