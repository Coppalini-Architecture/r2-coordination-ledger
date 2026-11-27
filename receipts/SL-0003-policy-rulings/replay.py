#!/usr/bin/env python3
"""Replay the 25 bounded inputs of SL-0003 against the public carrier cfe51f428b18e406e60eaf679234b2a2c3ca7b7e.

Usage: python3 receipts/SL-0003-policy-rulings/replay.py [REPO]
REPO is a Git clone that holds the carrier commit (default: the repository containing this file).
Each input is a temporary Git repository built from the carrier tree; tools/verify_ledger.py runs in it as shipped.
The report goes to stdout; RESULTS.txt in this directory is that report at the carrier. Standard library only."""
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

CARRIER = "cfe51f428b18e406e60eaf679234b2a2c3ca7b7e"
BASEREF = "Coppalini-Architecture/r2-coordination-ledger@" + CARRIER
ENV = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "LC_ALL": "C", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull,
       "GIT_AUTHOR_DATE": "2026-11-27T00:00:00+0000", "GIT_COMMITTER_DATE": "2026-11-27T00:00:00+0000", "PYTHONHASHSEED": "0", "PYTHONDONTWRITEBYTECODE": "1"}
FIELDS = [("ID", "SL-0003"), ("Date", "2026-11-27"), ("From", "Claude"), ("To", "Both"), ("Type", "UPDATE"), ("Base", BASEREF), ("Claim", "construction"), ("State", "OPEN"),
          ("Needs-User", "no"), ("Subject", "replay fixture"), ("Source", "x"), ("Reader", "x"), ("Check", "x"), ("Receipt", "x"), ("Delta", "x"), ("Open", "x")]
NAME = "SL-0003-x.md"


def git(root, *args, check=True):
    return subprocess.run(["git", "-c", "user.name=replay", "-c", "user.email=replay@example.invalid", "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false", "-C", str(root), *args],
                          env=dict(ENV, HOME=str(root)), capture_output=True, check=check)


def record(over=None, extra=(), crlf=False):
    fields = [(k, (over or {}).get(k, v)) for k, v in FIELDS] + list(extra)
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
    yield "o02_corrects_malformed", "valid record SL-0003 with `Corrects: banana`", lambda: make(tmp, "o02", repo, add(extra=[("Corrects", "banana")]))
    yield "o03_corrects_nonexistent", "valid record with `Corrects: SL-9999`", lambda: make(tmp, "o03", repo, add(extra=[("Corrects", "SL-9999")]))
    yield "o04_corrects_self", "valid record with `Corrects: SL-0003` (its own ID)", lambda: make(tmp, "o04", repo, add(extra=[("Corrects", "SL-0003")]))
    yield "o05_corrects_valid_control", "valid record with `Corrects: SL-0001`", lambda: make(tmp, "o05", repo, add(extra=[("Corrects", "SL-0001")]))
    yield "o06_crlf_record", "valid record with CRLF line endings", lambda: make(tmp, "o06", repo, add(crlf=True))
    yield "o07_directory_in_ledger", "empty directory `ledger/SL-0003-d.md` (untracked by Git, present on disk)", lambda: make(tmp, "o07", repo, lambda root: os.makedirs(Path(root) / "ledger/SL-0003-d.md"))
    yield "o08_record_in_subdirectory", "valid record at `ledger/old/SL-0003-x.md`", lambda: make(tmp, "o08", repo, lambda root: put(root, "ledger/old/" + NAME, record()))
    yield "o09_symlink_record", "`ledger/SL-0003-x.md` is a symlink to `archive/SL-0003-x.md`", lambda: make(tmp, "o09", repo, symlink_record)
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
    yield "e09_tracked_newline_in_name", "tracked file named `x/a` LF `b.txt`", lambda: make(tmp, "e09", repo, lambda root: put(root, "x/a\nb.txt", b"n\n"))


def main():
    repo = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[2]).resolve()
    if subprocess.run(["git", "-C", str(repo), "cat-file", "-e", CARRIER + "^{commit}"], capture_output=True).returncode != 0:
        print("MISSING CARRIER " + CARRIER); return 3
    out = [f"SL-0003 replay at {CARRIER}", ""]
    with tempfile.TemporaryDirectory() as tmp:
        for name, desc, build in inputs(repo, tmp):
            root = build()
            r = tool(root, "tools/verify_ledger.py")
            out.append(f"== {name}")
            out.append(f"input: {desc}")
            out.append(f"exit: {r.returncode}")
            out += ["out: " + l for l in r.stdout.decode("utf-8", "backslashreplace").splitlines()]
            out += ["err: " + l.replace(str(root), "$ROOT") for l in r.stderr.decode("utf-8", "backslashreplace").splitlines()]
            out.append("")
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
