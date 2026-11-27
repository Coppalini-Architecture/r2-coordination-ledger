#!/usr/bin/env python3
"""Carrier-path and digest helpers shared by the ledger tools."""

from __future__ import annotations

import hashlib
import subprocess
from pathlib import Path


class CarrierError(Exception):
    pass


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as carrier:
        for block in iter(lambda: carrier.read(131072), b""):
            digest.update(block)
    return digest.hexdigest()


def _tracked_paths(root: Path) -> list[Path] | None:
    if not (root / ".git").exists():
        return None
    try:
        result = subprocess.run(
            ["git", "-C", str(root), "ls-files", "-z"],
            text=False,
            capture_output=True,
            check=False,
        )
    except OSError as exc:
        raise CarrierError(f"Git index unavailable: {exc}") from exc
    if result.returncode != 0:
        raise CarrierError("Git index inspection failed")
    try:
        return [Path(raw.decode("utf-8")) for raw in result.stdout.split(b"\0") if raw]
    except UnicodeDecodeError as exc:
        raise CarrierError(f"tracked pathname is not UTF-8: {exc}") from exc


def carrier_paths(root: Path) -> list[Path]:
    """Return each carrier, excluding only the root manifest itself."""
    listed = _tracked_paths(root)
    if listed is None:
        listed = [
            path.relative_to(root)
            for path in root.rglob("*")
            if path.is_file() and ".git" not in path.relative_to(root).parts
        ]

    result: list[Path] = []
    for rel in listed:
        if rel.as_posix() == "MANIFEST.sha256":
            continue
        if rel.is_absolute() or ".." in rel.parts:
            raise CarrierError(f"invalid carrier path {rel}")
        path = root / rel
        if path.is_symlink():
            raise CarrierError(f"symlink carrier unsupported: {rel.as_posix()}")
        if not path.is_file():
            raise CarrierError(f"carrier missing or non-regular: {rel.as_posix()}")
        result.append(rel)
    return sorted(set(result), key=lambda path: path.as_posix())
