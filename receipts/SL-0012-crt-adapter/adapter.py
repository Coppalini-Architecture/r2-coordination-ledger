"""PHASE-CARRIER-CRT-ADAPTER: two orderings of the 548 addresses, one named permutation.

Carrier field `a` (SL-0010) is the 137-sector; here it is named `s`. The quarter phase `p` is named `q`.
Row-major tick   u = 137 q + s            (the SL-0010 tick t; the glyph and ring order).
CRT address      A = s + 137 ((q - s) mod 4), the unique A in 0..547 with A mod 4 = q and A mod 137 = s.
The adapter renames and reorders; it adds no state. SL-0010 bytes and readers are unchanged.
Declared, not established here: that A is the convention of the existing Moonlight address register.
Standard library only."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

sys.dont_write_bytecode = True

N_Q, N_S, N = 4, 137, 548


def _int(name: str, v, lo: int, hi: int) -> int:
    if type(v) is not int or not lo <= v < hi:
        raise ValueError(f"{name} out of range")
    return v


def row_from_qs(q: int, s: int) -> int:
    return N_S * _int("q", q, 0, N_Q) + _int("s", s, 0, N_S)


def qs_from_row(u: int) -> tuple[int, int]:
    _int("u", u, 0, N)
    return u // N_S, u % N_S


def crt_from_qs(q: int, s: int) -> int:
    _int("q", q, 0, N_Q); _int("s", s, 0, N_S)
    return s + N_S * ((q - s) % N_Q)


def qs_from_crt(A: int) -> tuple[int, int]:
    _int("A", A, 0, N)
    return A % N_Q, A % N_S


def crt_from_row(u: int) -> int:
    return crt_from_qs(*qs_from_row(u))


def row_from_crt(A: int) -> int:
    return row_from_qs(*qs_from_crt(A))


def crt_independent(q: int, s: int) -> int:
    """Textbook CRT: A = q*137*inv(137 mod 4, 4) + s*4*inv(4, 137) mod 548."""
    return (q * N_S * pow(N_S % N_Q, -1, N_Q) + s * N_Q * pow(N_Q, -1, N_S)) % N


def load_carrier():
    path = Path(__file__).resolve().parent.parent / "SL-0010-phase-carrier-001" / "carrier.py"
    spec = importlib.util.spec_from_file_location("sl0010_carrier", path)
    mod = sys.modules.get("sl0010_carrier") or importlib.util.module_from_spec(spec)
    sys.modules["sl0010_carrier"] = mod
    if not hasattr(mod, "State"):
        spec.loader.exec_module(mod)
    return mod


K = load_carrier()


def geometry_crt(state) -> str:
    """Second geometry reader: same SVG form as SL-0010, points placed at CRT addresses instead of row ticks."""
    return K.geometry_from_ticks(crt_from_row(state.t), crt_from_row(state.t_ref))


def decode_geometry_crt(text: str) -> tuple[int, int]:
    """Returns (A, A_ref) after the canonical-form check, then the row ticks (t, t_ref) they correspond to."""
    A, A_ref = K.decode_geometry(text)
    return row_from_crt(A), row_from_crt(A_ref)
