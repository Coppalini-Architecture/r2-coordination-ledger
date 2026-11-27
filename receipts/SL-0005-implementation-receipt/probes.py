#!/usr/bin/env python3
"""Edge probes outside the SL-0004 matrix: 12 bounded inputs against the verifier at a subject commit.

Usage: python3 receipts/SL-0005-implementation-receipt/probes.py [REPO [COMMIT]]
REPO is a Git clone (default: the repository containing this file); COMMIT defaults to HEAD.
Each input is a temporary Git repository built from the subject tree with the SL-0004 matrix fixtures (receipts/SL-0004-acceptance-matrix/matrix.py).
The report lists exit status, first stdout line and stderr per input. No expectation is registered: the probes record behavior, and the record names which results bear on an open item.
Standard library only."""
from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
import tempfile
from pathlib import Path


sys.dont_write_bytecode = True


def main() -> int:
    repo = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[2]).resolve()
    ref = sys.argv[2] if len(sys.argv) > 2 else "HEAD"
    r = subprocess.run(["git", "-C", str(repo), "rev-parse", "--verify", ref + "^{commit}"], capture_output=True, text=True)
    if r.returncode != 0:
        print("MISSING CARRIER " + ref); return 3
    commit = r.stdout.strip()
    spec = importlib.util.spec_from_file_location("matrix", Path(__file__).resolve().parents[1] / "SL-0004-acceptance-matrix" / "matrix.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    names = subprocess.run(["git", "-C", str(repo), "ls-tree", "--name-only", commit, "ledger/"], capture_output=True, text=True, check=True).stdout.split()
    serial = max(int(n.split("SL-")[1][:4]) for n in names if "SL-" in n) + 1
    m.CARRIER, m.ID, m.NAME = commit, f"SL-{serial:04d}", f"SL-{serial:04d}-x.md"
    m.BASEREF = "Coppalini-Architecture/r2-coordination-ledger@" + commit
    cases = [
        ("p01_corrects_arabic_indic_digits", "`Corrects: SL-٠٠٠١`", m.add(extra=[("Corrects", "SL-٠٠٠١")])),
        ("p02_corrects_serial_zero", "`Corrects: SL-0000`", m.add(extra=[("Corrects", "SL-0000")])),
        ("p03_corrects_higher_serial", "`Corrects: SL-%04d` (the serial after the fixture)" % (serial + 1), m.add(extra=[("Corrects", "SL-%04d" % (serial + 1))])),
        ("p04_corrects_lowercase", "`Corrects: sl-0001`", m.add(extra=[("Corrects", "sl-0001")])),
        ("p05_corrects_previous_record", "`Corrects: SL-%04d` (the immediately lower serial)" % (serial - 1), m.add(extra=[("Corrects", "SL-%04d" % (serial - 1))])),
        ("p06_corrects_trailing_space", "`Corrects: SL-0001` followed by one space", m.add(extra=[("Corrects", "SL-0001 ")])),
        ("p07_corrects_five_digits", "`Corrects: SL-00001`", m.add(extra=[("Corrects", "SL-00001")])),
        ("p08_corrects_empty", "`Corrects:` with an empty value", m.add(extra=[("Corrects", "")])),
        ("p09_hidden_file_in_ledger", "tracked empty file `ledger/.keep`", lambda root: m.put(root, "ledger/.keep", b"")),
        ("p10_symlink_to_directory", "`ledger/old` symlink to `../receipts`", lambda root: os.symlink("../receipts", Path(root) / "ledger" / "old")),
        ("p11_dangling_symlink", "`ledger/SL-0099-z.md` symlink to a missing target", lambda root: os.symlink("nowhere", Path(root) / "ledger" / "SL-0099-z.md")),
        ("p12_valid_record_control", "valid record at the next serial, no `Corrects`", m.add()),
    ]
    out = [f"SL-0005 probes at {commit}", f"fixture serial {m.ID}", ""]
    with tempfile.TemporaryDirectory() as tmp:
        for name, desc, fn in cases:
            root = m.make(tmp, name[:3], repo, fn)
            res = m.tool(root, "tools/verify_ledger.py")
            so = res.stdout.decode("utf-8", "backslashreplace").splitlines()
            se = res.stderr.decode("utf-8", "backslashreplace").replace(str(root), "$ROOT").splitlines()
            out += [f"== {name}", f"input: {desc}", f"exit: {res.returncode}", "out: " + (so[0] if so else ""), *["err: " + l for l in se], ""]
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
