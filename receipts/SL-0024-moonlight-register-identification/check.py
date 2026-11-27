"""SL-0024 check: public Moonlight register source and SL-0012 CRT identification.
Standard library only; no bytecode written. Prints PASS/FAIL lines and RESULT PASS|FAIL.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = HERE / "MOONLIGHT-LAMBDA-001.schema.json"
OK = True


def line(label: str, condition: bool, extra: str = "") -> None:
    global OK
    OK = OK and bool(condition)
    print(("PASS " if condition else "FAIL ") + label + (" " + extra if extra else ""))


def load_adapter():
    path = ROOT / "receipts" / "SL-0012-crt-adapter" / "adapter.py"
    spec = importlib.util.spec_from_file_location("sl0012_adapter", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


A = load_adapter()
raw = SOURCE.read_bytes()
schema = json.loads(raw)
digest = hashlib.sha256(raw).hexdigest()

print("SL-0024 Moonlight register identification\n")
print("[public source carrier]")
line("retained schema bytes have the public MOONLIGHT-Lambda SHA-256", digest == "c85c2f34eb9ff6fd2e01463be9f7eb6afb5414a8eb97ddd24fb5fac59675caad", digest)
line("schema identity is CoppaliniArchitecture.MOONLIGHT-Lambda/v0.3", schema.get("schema") == "CoppaliniArchitecture.MOONLIGHT-Lambda/v0.3")
line("schema names the Moonlight reader and pins its bytes", schema["sources"]["moonlight_reader"] == {
    "path": "/models/view/moonlight-phase-reader-v0.8.4.html",
    "sha256": "70adec4bc28bf55590920cd3f402d469bbc592e2dbadd2409e69e6ea2ca080cb",
})
line("finite address schema fixes q, s and a domains", schema["finite_address"]["domains"] == {"q": "0..3", "s": "0..136", "a": "0..547"})

print("\n[SL-0012 register identification]")
law = "a = s + 137 * mod(q - s, 4)"
line("public Dome receipt law is a = s + 137 * mod(q - s, 4)", schema["dome_receipt"]["dome"]["law"] == law)
line("public schema requires a mod 4 = q and a mod 137 = s", schema["finite_address"]["encoding"] == "a mod 4 = q; a mod 137 = s")
line("source law equals the SL-0012 CRT adapter over all 548 q,s pairs", all(
    A.crt_from_qs(q, s) == s + 137 * ((q - s) % 4)
    for q in range(4) for s in range(137)))
line("SL-0012 CRT addresses satisfy the public source residues over all 548 q,s pairs", all(
    (a := A.crt_from_qs(q, s)) % 4 == q and a % 137 == s
    for q in range(4) for s in range(137)))
line("the public source and SL-0012 adapter use the same q - s ordering and the same s sector origin", all(
    A.qs_from_crt(A.crt_from_qs(q, s)) == (q, s)
    for q in range(4) for s in range(137)))

print("\n[bound]")
line("the source gives lambda_ML the Moonlight phase-tick office at 1/2520 turn", schema["coordinate_separation"]["lambda_ML"] == "MOONLIGHT phase tick / 2520 turn")
line("the source retains the coordinate separation among lambda_ML, lambda_R and Lambda_ax", schema["coordinate_separation"]["rule"] == "No identity or adapter between these coordinates is supplied by this schema.")

print("\nRESULT " + ("PASS" if OK else "FAIL"))
sys.exit(0 if OK else 1)
