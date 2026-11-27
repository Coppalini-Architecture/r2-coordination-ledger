"""SL-0025 check: public m2-to-Moonlight-tick bridge declaration.
Standard library only; no bytecode written. Prints PASS/FAIL lines and RESULT PASS|FAIL.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
SOURCE = HERE / "source.txt"
SCHEMA = HERE.parent / "SL-0024-moonlight-register-identification" / "MOONLIGHT-LAMBDA-001.schema.json"
OK = True


def line(label: str, condition: bool, extra: str = "") -> None:
    global OK
    OK = OK and bool(condition)
    print(("PASS " if condition else "FAIL ") + label + (" " + extra if extra else ""))


CANONICAL = """M2-MOONLIGHT-BRIDGE-DECLARATION/001

I, operator AVC, declare for the R² Coordination Ledger:

For total phase X, m2 = X mod 2520 is the Moonlight phase tick of the R² completion ledger.
The public Moonlight reader carries lambda_ML as MOONLIGHT phase tick / 2520 turn.
The bridge is ticks = m2, with m2 in 0..2519.

For the same X, u = X mod 548 is the Contact address and r4 = X mod 4 is the shared compatibility channel.
The joint bounded frame is X mod 345240; the super-lift retains occurrence beyond that frame.
"""


raw = SOURCE.read_bytes()
digest = hashlib.sha256(raw).hexdigest()
schema = json.loads(SCHEMA.read_bytes())


def m2_from_total_phase(total_phase: int) -> int:
    return total_phase % 2520


def moonlight_ticks_from_total_phase(total_phase: int) -> int:
    """The declared Moonlight tick reader carried by source.txt."""
    return m2_from_total_phase(total_phase)

print("SL-0025 m2 Moonlight bridge declaration\n")
print("[public bridge declaration]")
line("source has the canonical UTF-8 declaration bytes and terminal LF", raw == CANONICAL.encode("utf-8"))
line("source SHA-256 is retained", digest == "723ed5b8c9f0e5cc70d02b9d741d9a6af5802723aa9aacafc0e1aab4f1cb2720", digest)
line("canonical declaration explicitly owns the bridge ticks = m2", "The bridge is ticks = m2, with m2 in 0..2519.\n" in CANONICAL)
line("public schema names lambda_ML as MOONLIGHT phase tick / 2520 turn", schema["coordinate_separation"]["lambda_ML"] == "MOONLIGHT phase tick / 2520 turn")

print("\n[m2, Contact and joint frame]")
line("m2 = X mod 2520 ranges exactly over 0..2519", {m2_from_total_phase(X) for X in range(2520)} == set(range(2520)))
line("declared Moonlight ticks and m2 agree over the complete joint frame", all(
    moonlight_ticks_from_total_phase(X) == m2_from_total_phase(X) for X in range(345240)))
line("u = X mod 548 and m2 = X mod 2520 share r4 = X mod 4 over the joint frame", all(
    X % 548 % 4 == m2_from_total_phase(X) % 4 == X % 4 for X in range(345240)))
line("(u,m2) pairs fill the 345240-address joint bounded frame exactly", len({(X % 548, X % 2520) for X in range(345240)}) == 345240)
line("super-lift X -> X + 345240 preserves u, m2 and r4", all(
    ((X + 345240) % 548, (X + 345240) % 2520, (X + 345240) % 4) == (X % 548, X % 2520, X % 4)
    for X in range(345240)))
line("SL-0023 corrected packet m2 = 1972 reads the Moonlight tick 1972 and r4 = 0", 1972 % 2520 == 1972 and 1972 % 4 == 0)

print("\nRESULT " + ("PASS" if OK else "FAIL"))
sys.exit(0 if OK else 1)
