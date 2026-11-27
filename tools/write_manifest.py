#!/usr/bin/env python3
"""Write the deterministic SHA-256 manifest for this repository."""

from __future__ import annotations

import sys
from pathlib import Path

sys.dont_write_bytecode = True

from ledger_paths import CarrierError, carrier_paths, sha256

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "MANIFEST.sha256"
def main() -> int:
    try:
        rows = [f"{sha256(ROOT / rel)}  {rel.as_posix()}" for rel in carrier_paths(ROOT)]
        OUT.write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
        print(f"MANIFEST PASS {len(rows)} carriers")
        return 0
    except (CarrierError, OSError, UnicodeError) as exc:
        print(f"MANIFEST FAIL {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
