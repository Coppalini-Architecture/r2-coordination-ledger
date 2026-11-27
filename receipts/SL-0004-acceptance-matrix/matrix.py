#!/usr/bin/env python3
"""Acceptance matrix for SL-0003 rulings 1, 2, 3 and 5: 28 bounded inputs with pre-registered expected outcomes.

Usage: python3 receipts/SL-0004-acceptance-matrix/matrix.py [REPO [COMMIT]]
REPO is a Git clone (default: the repository containing this file); COMMIT is the subject commit whose tools/verify_ledger.py is audited (default: HEAD).
Each input is a temporary Git repository built from the subject tree, with the fixture record at the next free serial; the verifier runs in it as shipped.
Per input the report gives the expected class, the observed class and MATCH or DIFF. Exit 0 when every input matches, 1 otherwise, 3 when the commit is absent.
Classes: PASS (exit 0, stdout starts LEDGER PASS); FAIL (nonzero exit, stderr starts LEDGER FAIL, no traceback); UNVERIFIED (nonzero exit, HISTORY UNVERIFIED in the output, no traceback).
Standard library only."""
from __future__ import annotations

import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

CARRIER = ""
BASEREF = ""
ID = ""
NAME = ""
DIRNAME = ""
ENV = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "LC_ALL": "C", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull,
       "GIT_AUTHOR_DATE": "2026-11-27T00:00:00+0000", "GIT_COMMITTER_DATE": "2026-11-27T00:00:00+0000", "PYTHONHASHSEED": "0", "PYTHONDONTWRITEBYTECODE": "1"}
FIELDS = [("ID", ""), ("Date", "2026-11-27"), ("From", "Claude"), ("To", "Both"), ("Type", "UPDATE"), ("Base", ""), ("Claim", "construction"), ("State", "OPEN"),
          ("Needs-User", "no"), ("Subject", "replay fixture"), ("Source", "x"), ("Reader", "x"), ("Check", "x"), ("Receipt", "x"), ("Delta", "x"), ("Open", "x")]


# Pre-registered expectations. Ruling column: R1 shallow history, R2 Corrects, R3 flat ledger, R5 index bytes; "none" = no ruling, class pinned to the baseline at 4fb5cf6.
EXPECT = {
    "o01_shallow_carrier_after_edit": ("UNVERIFIED", "R1"), "e01_shallow_native_clone": ("UNVERIFIED", "R1"),
    "o02_corrects_malformed": ("FAIL", "R2"), "o03_corrects_nonexistent": ("FAIL", "R2"), "o04_corrects_self": ("FAIL", "R2"),
    "o05_corrects_valid_control": ("PASS", "R2"), "g01_corrects_duplicate": ("FAIL", "R2"),
    "o07_directory_in_ledger": ("FAIL", "R3"), "o08_record_in_subdirectory": ("FAIL", "R3"), "o09_symlink_record": ("FAIL", "R3"), "g03_unmatched_regular_file": ("FAIL", "R3"),
    "e03_index_crlf_line_endings": ("FAIL", "R5"), "g02_index_bom": ("FAIL", "R5"),
    "e02_index_no_terminal_newline": ("FAIL", "R5"), "e04_index_compact_equal_value": ("FAIL", "R5"),
    "o06_crlf_record": ("BASELINE", "none"), "o10_date_arabic_indic_digits": ("BASELINE", "none"), "o11_whitespace_only_subject": ("BASELINE", "none"),
    "o12_base_commit_url": ("BASELINE", "none"), "o13_base_uppercase_hex": ("BASELINE", "none"), "o14_nul_in_value": ("BASELINE", "none"),
    "o15_line_separator_in_value": ("BASELINE", "none"), "o16_lone_cr_in_value": ("BASELINE", "none"), "e05_untracked_file_in_worktree": ("BASELINE", "none"),
    "e06_tracked_file_missing_in_worktree": ("BASELINE", "none"), "e07_tracked_symlink_carrier": ("BASELINE", "none"),
    "e08_tracked_non_utf8_name": ("BASELINE", "R4"), "e09_tracked_newline_in_name": ("BASELINE", "none"),
}


def classify(rc, out, err):
    text = out + err
    if "Traceback" in text: return "TRACEBACK"
    if rc == 0: return "PASS"
    if "HISTORY UNVERIFIED" in text: return "UNVERIFIED"
    return "FAIL" if err.startswith("LEDGER FAIL") else "ERROR"


def git(root, *args, check=True):
    return subprocess.run(["git", "-c", "user.name=replay", "-c", "user.email=replay@example.invalid", "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false", "-C", str(root), *args],
                          env=dict(ENV, HOME=str(root)), capture_output=True, check=check)


def record(over=None, extra=(), crlf=False):
    fixed = {"ID": ID, "Base": BASEREF}
    fields = [(k, (over or {}).get(k, fixed.get(k, v))) for k, v in FIELDS] + list(extra)
    text = "\n".join(f"{k}: {v}" for k, v in fields) + "\n---\n\n## Note\n\nreplay fixture\n"
    return (text.replace("\n", "\r\n") if crlf else text).encode("utf-8")


def put(root, rel, data):
    path = os.path.join(os.fsencode(root), rel if isinstance(rel, bytes) else rel.encode("utf-8"))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as handle:
        handle.write(data)


def tool(root, *args):
    return subprocess.run([sys.executable, *args], cwd=root, env=dict(ENV, HOME=str(root)), capture_output=True, check=False)


def regen(root, index=True, manifest=True):
    git(root, "add", "-A", "-f")
    if index: tool(root, "tools/verify_ledger.py", "--write-index")
    if manifest: tool(root, "tools/write_manifest.py")
    git(root, "add", "-A", "-f"); git(root, "commit", "-q", "--allow-empty", "-m", "fixture")


def make(parent, name, repo, mutate=None, regen_mode="both", after=None):
    root = Path(parent) / name
    root.mkdir()
    data = subprocess.run(["git", "-C", str(repo), "archive", CARRIER], capture_output=True, check=True).stdout
    tarfile.open(fileobj=io.BytesIO(data)).extractall(root, filter="data")
    git(root, "init", "-q"); git(root, "add", "-A", "-f"); git(root, "commit", "-q", "-m", "carrier")
    if mutate: mutate(root)
    if regen_mode == "both": regen(root)
    elif regen_mode == "manifest": regen(root, index=False)
    else: git(root, "add", "-A", "-f"); git(root, "commit", "-q", "--allow-empty", "-m", "fixture")
    return after(root) if after else root


def shallow(root):
    dest = Path(str(root) + "-shallow")
    subprocess.run(["git", "clone", "-q", "--depth", "1", "file://" + str(root), str(dest)], env=dict(ENV, HOME=str(root)), check=True, capture_output=True)
    return dest


def index_edit(fn):
    def mutate(root): put(root, "index.json", fn((Path(root) / "index.json").read_bytes()))
    return mutate


def edit_sl1(root): (Path(root) / "ledger/SL-0001-bootstrap.md").write_bytes((Path(root) / "ledger/SL-0001-bootstrap.md").read_bytes() + b"\nedited\n")


def add(over=None, extra=(), crlf=False):
    return lambda root: put(root, "ledger/" + NAME, record(over, extra, crlf))


def symlink_record(root):
    put(root, "archive/" + NAME, record()); os.symlink("../archive/" + NAME, Path(root) / "ledger" / NAME)


def symlink_carrier(root):
    put(root, "x/real.txt", b"r\n"); os.symlink("real.txt", Path(root) / "x/link.txt")


def untracked_after(root): put(root, "x/untracked.txt", b"u\n"); return root


def missing_after(root): os.remove(Path(root) / "README.md"); return root


def inputs(repo, tmp):
    two_commit = lambda root: (put(root, "x/second.txt", b"s\n"))
    yield "o01_shallow_carrier_after_edit", "SL-0001 body edited and committed; verifier run in a depth-1 clone", lambda: make(tmp, "o01", repo, edit_sl1, after=shallow)
    yield "o02_corrects_malformed", f"valid record {ID} with `Corrects: banana`", lambda: make(tmp, "o02", repo, add(extra=[("Corrects", "banana")]))
    yield "o03_corrects_nonexistent", "valid record with `Corrects: SL-9999`", lambda: make(tmp, "o03", repo, add(extra=[("Corrects", "SL-9999")]))
    yield "o04_corrects_self", f"valid record with `Corrects: {ID}` (its own ID)", lambda: make(tmp, "o04", repo, add(extra=[("Corrects", ID)]))
    yield "o05_corrects_valid_control", "valid record with `Corrects: SL-0001`", lambda: make(tmp, "o05", repo, add(extra=[("Corrects", "SL-0001")]))
    yield "o06_crlf_record", "valid record with CRLF line endings", lambda: make(tmp, "o06", repo, add(crlf=True))
    yield "o07_directory_in_ledger", f"empty directory `ledger/{DIRNAME}` (untracked by Git, present on disk)", lambda: make(tmp, "o07", repo, lambda root: os.makedirs(Path(root) / "ledger" / DIRNAME))
    yield "o08_record_in_subdirectory", f"valid record at `ledger/old/{NAME}`", lambda: make(tmp, "o08", repo, lambda root: put(root, "ledger/old/" + NAME, record()))
    yield "o09_symlink_record", f"`ledger/{NAME}` is a symlink to `archive/{NAME}`", lambda: make(tmp, "o09", repo, symlink_record)
    yield "o10_date_arabic_indic_digits", "valid record with `Date: ٢٠٢٦-١١-٢٧`", lambda: make(tmp, "o10", repo, add({"Date": "٢٠٢٦-١١-٢٧"}))
    yield "o11_whitespace_only_subject", "valid record with `Subject:` one space", lambda: make(tmp, "o11", repo, add({"Subject": " "}))
    yield "o12_base_commit_url", "valid record with `Base` as a GitHub commit URL", lambda: make(tmp, "o12", repo, add({"Base": "https://github.com/Coppalini-Architecture/r2-coordination-ledger/commit/" + CARRIER}))
    yield "o13_base_uppercase_hex", "valid record with `Base` hex in upper case", lambda: make(tmp, "o13", repo, add({"Base": "Coppalini-Architecture/r2-coordination-ledger@" + CARRIER.upper()}))
    yield "o14_nul_in_value", "valid record with a NUL byte inside `Subject`", lambda: make(tmp, "o14", repo, add({"Subject": "a\x00b"}))
    yield "o15_line_separator_in_value", "valid record with U+2028 inside `Subject`", lambda: make(tmp, "o15", repo, add({"Subject": "a b"}))
    yield "o16_lone_cr_in_value", "valid record with a lone CR inside `Subject`", lambda: make(tmp, "o16", repo, add({"Subject": "a\rb"}))
    yield "e01_shallow_native_clone", "the carrier tree in a two-commit repository, verifier run in a depth-1 clone", lambda: make(tmp, "e01", repo, two_commit, after=shallow)
    yield "e02_index_no_terminal_newline", "`index.json` without its final LF; manifest regenerated", lambda: make(tmp, "e02", repo, index_edit(lambda b: b[:-1]), "manifest")
    yield "e03_index_crlf_line_endings", "`index.json` with CRLF line endings; manifest regenerated", lambda: make(tmp, "e03", repo, index_edit(lambda b: b.replace(b"\n", b"\r\n")), "manifest")
    yield "e04_index_compact_equal_value", "`index.json` as compact JSON of the same value, one LF; manifest regenerated", lambda: make(tmp, "e04", repo, index_edit(lambda b: json.dumps(json.loads(b.decode("utf-8")), separators=(",", ":")).encode() + b"\n"), "manifest")
    yield "e05_untracked_file_in_worktree", "committed carrier plus untracked `x/untracked.txt`", lambda: make(tmp, "e05", repo, after=untracked_after)
    yield "e06_tracked_file_missing_in_worktree", "committed carrier with tracked `README.md` deleted from the worktree", lambda: make(tmp, "e06", repo, after=missing_after)
    yield "e07_tracked_symlink_carrier", "tracked `x/link.txt` symlink to `x/real.txt`", lambda: make(tmp, "e07", repo, symlink_carrier)
    yield "e08_tracked_non_utf8_name", "tracked file named `x/` plus byte 0xFF plus `.txt`", lambda: make(tmp, "e08", repo, lambda root: put(root, b"x/\xff.txt", b"n\n"))
    yield "g01_corrects_duplicate", "valid record with `Corrects: SL-0001` twice", lambda: make(tmp, "g01", repo, add(extra=[("Corrects", "SL-0001"), ("Corrects", "SL-0001")]))
    yield "g02_index_bom", "`index.json` with a UTF-8 BOM prefix; manifest regenerated", lambda: make(tmp, "g02", repo, index_edit(lambda b: b"\xef\xbb\xbf" + b), "manifest")
    yield "g03_unmatched_regular_file", "tracked regular file `ledger/notes.txt`", lambda: make(tmp, "g03", repo, lambda root: put(root, "ledger/notes.txt", b"n\n"))
    yield "e09_tracked_newline_in_name", "tracked file named `x/a` LF `b.txt`", lambda: make(tmp, "e09", repo, lambda root: put(root, "x/a\nb.txt", b"n\n"))


def main():
    global CARRIER, BASEREF, ID, NAME, DIRNAME
    repo = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[2]).resolve()
    ref = sys.argv[2] if len(sys.argv) > 2 else "HEAD"
    r = subprocess.run(["git", "-C", str(repo), "rev-parse", "--verify", ref + "^{commit}"], capture_output=True, text=True)
    if r.returncode != 0:
        print("MISSING CARRIER " + ref); return 3
    CARRIER = r.stdout.strip()
    names = subprocess.run(["git", "-C", str(repo), "ls-tree", "--name-only", CARRIER, "ledger/"], capture_output=True, text=True, check=True).stdout.split()
    serial = max(int(n.split("SL-")[1][:4]) for n in names if "SL-" in n) + 1
    ID, NAME, DIRNAME = f"SL-{serial:04d}", f"SL-{serial:04d}-x.md", f"SL-{serial:04d}-d.md"
    BASEREF = "Coppalini-Architecture/r2-coordination-ledger@" + CARRIER
    out = [f"SL-0004 acceptance matrix at {CARRIER}", f"fixture serial {ID}", ""]
    diffs, baseline = 0, {}
    with tempfile.TemporaryDirectory() as tmp:
        rows = []
        for name, desc, build in inputs(repo, tmp):
            root = build()
            r = tool(root, "tools/verify_ledger.py")
            so, se = r.stdout.decode("utf-8", "backslashreplace"), r.stderr.decode("utf-8", "backslashreplace").replace(str(root), "$ROOT")
            rows.append((name, desc, r.returncode, so, se, classify(r.returncode, so, se)))
    for name, desc, rc, so, se, cls in rows:
        want, ruling = EXPECT[name]
        verdict = "MATCH" if want == "BASELINE" or want == cls else "DIFF"
        diffs += verdict == "DIFF"
        out += [f"== {name}", f"input: {desc}", f"ruling: {ruling}", f"expected: {want}", f"observed: {cls}", f"verdict: {verdict}", f"exit: {rc}"]
        out += ["out: " + l for l in so.splitlines()] + ["err: " + l for l in se.splitlines()] + [""]
    out.append(f"SUMMARY inputs={len(rows)} diff={diffs}")
    print("\n".join(out))
    return 1 if diffs else 0


if __name__ == "__main__":
    raise SystemExit(main())
