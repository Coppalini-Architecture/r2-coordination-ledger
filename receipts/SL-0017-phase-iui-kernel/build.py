"""Builds phase-iui.html from iui.template.html, kernel.js and RESULTS.txt. `python3 build.py --check` fails when the committed page differs.
Run from anywhere: python3 receipts/SL-0017-phase-iui-kernel/build.py [--check]"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent


def table_digest() -> str:
    path = HERE.parent / "SL-0010-phase-carrier-001" / "carrier.py"
    spec = importlib.util.spec_from_file_location("sl0010_carrier", path)
    mod = sys.modules.get("sl0010_carrier") or importlib.util.module_from_spec(spec)
    sys.modules["sl0010_carrier"] = mod
    if not hasattr(mod, "State"):
        spec.loader.exec_module(mod)
    return hashlib.sha256(",".join(f"{x}:{y}" for x, y in mod.table()).encode()).hexdigest()


def build() -> str:
    tpl = (HERE / "iui.template.html").read_text(encoding="utf-8")
    kernel = (HERE / "kernel.js").read_text(encoding="utf-8")
    results = (HERE / "RESULTS.txt").read_text(encoding="utf-8") if (HERE / "RESULTS.txt").exists() else "pending\n"
    out = (tpl.replace("/*KERNEL*/", kernel).replace("/*RESULTS_JSON*/", json.dumps(results).replace("</", "<\\/"))
              .replace("/*RESULTS_SHA*/", hashlib.sha256(results.encode("utf-8")).hexdigest()).replace("/*TABLE_DIGEST*/", table_digest()))
    return out


if __name__ == "__main__":
    page = build()
    target = HERE / "phase-iui.html"
    if "--check" in sys.argv:
        ok = target.exists() and target.read_text(encoding="utf-8") == page
        print("BUILD PASS" if ok else "BUILD FAIL")
        sys.exit(0 if ok else 1)
    target.write_text(page, encoding="utf-8", newline="\n")
    print(f"wrote {target.name} ({len(page)} bytes)")
