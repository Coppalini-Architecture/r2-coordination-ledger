#!/usr/bin/env python3
"""Write the deterministic SHA-256 manifest for this repository."""

from __future__ import annotations

import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "MANIFEST.sha256"
EXCLUDED = {".git", "__pycache__", "MANIFEST.sha256"}


def paths() -> list[Path]:
    result: list[Path] = []
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT)
        if any(part in EXCLUDED for part in rel.parts):
            continue
        result.append(rel)
    return sorted(result, key=lambda p: p.as_posix())


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as carrier:
        for block in iter(lambda: carrier.read(131072), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    rows = [f"{sha256(ROOT / rel)}  {rel.as_posix()}" for rel in paths()]
    OUT.write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
    print(f"MANIFEST PASS {len(rows)} carriers")


if __name__ == "__main__":
    main()
