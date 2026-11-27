"""PUBLIC-DECLARATION-REPAIR-001: retained public-statement carrier."""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = (
    "Coppalini-Architecture/r2-coordination-ledger@13fa4bc47a17c3711c4c2b7d123d700769d77ff4 "
    "(statements/AVC-2026-11-27.txt)\n"
    "https://anth2o.livejournal.com/12743.html\n"
)
TEXT = (
    "I, operator AVC, declare: in the R² Coordination Ledger, SL-NNNN means exactly "
    "four ASCII digits [0-9]; in RETURN-SILENCE-001, Au → Golden Silence names "
    "\\(\\Phi(\\pi)\\) as the zero-residual return with \\(\\pi\\)-frame readout "
    "\\(u \\bmod 274\\).\n"
).encode("utf-8")
SHA256 = "b10174bc4b0aa3a61a9f9fd2e339d8b68d2adad8de3e8a1d7f12b14f0339b624"


def report() -> list[str]:
    source = (HERE / "source.txt").read_text(encoding="utf-8")
    mirror = (ROOT / "statements/AVC-2026-11-27.txt").read_bytes()
    lines: list[str] = ["PUBLIC-DECLARATION-REPAIR-001 check", ""]
    ok = True

    def line(label: str, condition: bool, extra: str = "") -> None:
        nonlocal ok
        ok = ok and condition
        lines.append(f"{'PASS' if condition else 'FAIL'} {label}" + (f" {extra}" if extra else ""))

    line("public GitHub source carrier is retained", source == SOURCE)
    line("GitHub mirror has exact canonical UTF-8 bytes", mirror == TEXT, f"bytes={len(mirror)}")
    line("GitHub mirror SHA-256 is pinned", hashlib.sha256(mirror).hexdigest() == SHA256, SHA256)
    line("statement carries the SL-NNNN ASCII lexical ruling", b"SL-NNNN means exactly four ASCII digits [0-9]" in mirror)
    line("statement carries the Au to Golden Silence Phi(pi) typing", b"Au \xe2\x86\x92 Golden Silence names \\(\\Phi(\\pi)\\)" in mirror)
    lines += ["", "RESULT PASS" if ok else "RESULT FAIL"]
    return lines


def main() -> int:
    first, second = report(), report()
    if first != second:
        print("NONDETERMINISTIC")
        return 1
    print("\n".join(first))
    return 0 if first[-1] == "RESULT PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
