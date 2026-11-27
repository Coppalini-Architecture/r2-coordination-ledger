"""PHASE-CARRIER-001: one canonical state, five direct readers, five inverse readers.

State S = (schema, bytes, address a, lift n, turn k, palette version, lexicon version) with n = 4c + p (floor division, p in 0..3).
Tick t = 137*p + a in 0..547. Reference x_t = (n - k, a); current x_{t+1} = (n, a); the turn is C1^k.
Readers: glyph (ASCII grid), algebra (exact row), geometry (SVG coordinate payload from an integer table), colour (OKLCH), language (word tokens).
Exact data are integers; trigonometry appears only in the one-time generation of the integer coordinate table, by Decimal series (no floating point).
Declared, not derived: palette 1 (chroma and lightness steps), lexicon 1 (quarter names, grammar), the glyph topology, the table radius and rounding.
Standard library only."""
from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from decimal import ROUND_HALF_EVEN, Decimal, localcontext
from functools import lru_cache

sys.dont_write_bytecode = True

SCHEMA = "R2-PHASE-CARRIER/001"
N_ADDR = 137
N_TICK = 548
RADIUS = 1000
PALETTE = 1
LEXICON = 1
QUARTERS = ("north", "east", "south", "west")
PI = Decimal("3.1415926535897932384626433832795028841971693993751058209749445923078164062862")
INT = r"(0|-?[1-9][0-9]*)"
C1_POWERS = (((1, 0), (0, 1)), ((0, -1), (1, 0)), ((-1, 0), (0, -1)), ((0, 1), (-1, 0)))


@dataclass(frozen=True)
class State:
    n: int
    a: int
    k: int

    def __post_init__(self) -> None:
        for name in ("n", "a", "k"):
            if type(getattr(self, name)) is not int:
                raise ValueError(f"{name} must be an int")
        if not 0 <= self.a < N_ADDR:
            raise ValueError("a out of range 0..136")

    @property
    def c(self) -> int: return self.n // 4
    @property
    def p(self) -> int: return self.n % 4
    @property
    def t(self) -> int: return N_ADDR * self.p + self.a
    @property
    def n_ref(self) -> int: return self.n - self.k
    @property
    def c_ref(self) -> int: return self.n_ref // 4
    @property
    def p_ref(self) -> int: return self.n_ref % 4
    @property
    def t_ref(self) -> int: return N_ADDR * self.p_ref + self.a
    @property
    def d(self) -> int:
        r = self.k % 4
        return min(r, 4 - r)


def canonical_bytes(s: State) -> bytes:
    return f"{SCHEMA} n={s.n} a={s.a:03d} k={s.k} palette={PALETTE} lexicon={LEXICON}\n".encode("ascii")


def decode_bytes(raw: bytes) -> State:
    m = re.fullmatch(rf"{re.escape(SCHEMA)} n={INT} a=([0-9]{{3}}) k={INT} palette={PALETTE} lexicon={LEXICON}\n", raw.decode("ascii"))
    if m is None:
        raise ValueError("canonical bytes rejected")
    return State(int(m.group(1)), int(m.group(2)), int(m.group(3)))


@lru_cache(maxsize=1)
def table() -> tuple[tuple[int, int], ...]:
    """Integer coordinates (x, y) = round_half_even(1000 * (cos, sin)(2*pi*t/548)), by Decimal Taylor series."""
    out = []
    with localcontext() as ctx:
        ctx.prec = 80
        for t in range(N_TICK):
            theta = PI * t / (N_TICK // 2)
            sin = cos = Decimal(0)
            term_c, term_s = Decimal(1), theta
            for m in range(0, 90):
                cos += term_c
                sin += term_s
                term_c = -term_c * theta * theta / ((2 * m + 1) * (2 * m + 2))
                term_s = -term_s * theta * theta / ((2 * m + 2) * (2 * m + 3))
            out.append((int((RADIUS * cos).quantize(Decimal(1), rounding=ROUND_HALF_EVEN)), int((RADIUS * sin).quantize(Decimal(1), rounding=ROUND_HALF_EVEN))))
    return tuple(out)


def _matrix_text(mat) -> str:
    return f"[[{mat[0][0]},{mat[0][1]}],[{mat[1][0]},{mat[1][1]}]]"


def glyph(s: State) -> str:
    rows = [["."] * N_ADDR for _ in range(4)]
    rows[s.p_ref][s.a] = "o"
    rows[s.p][s.a] = "@" if s.p == s.p_ref else "#"
    return "\n".join(["R2-GLYPH/1", *("".join(r) for r in rows), f"c={s.c} c_ref={s.c_ref}"]) + "\n"


def decode_glyph(text: str) -> State:
    lines = text.split("\n")
    if len(lines) != 7 or lines[6] != "" or lines[0] != "R2-GLYPH/1":
        raise ValueError("glyph frame rejected")
    cur, ref = [], []
    for p in range(4):
        row = lines[1 + p]
        if len(row) != N_ADDR or set(row) - set(".o#@"):
            raise ValueError("glyph row rejected")
        for a, ch in enumerate(row):
            if ch in "#@": cur.append((p, a))
            if ch in "o@": ref.append((p, a))
    m = re.fullmatch(rf"c={INT} c_ref={INT}", lines[5])
    if len(cur) != 1 or len(ref) != 1 or cur[0][1] != ref[0][1] or m is None:
        raise ValueError("glyph cells rejected")
    n, n_ref = 4 * int(m.group(1)) + cur[0][0], 4 * int(m.group(2)) + ref[0][0]
    return State(n, cur[0][1], n - n_ref)


def algebra(s: State) -> str:
    return f"n={s.n} c={s.c} p={s.p} a={s.a:03d} t={s.t} k={s.k} C1^k={_matrix_text(C1_POWERS[s.k % 4])}"


def decode_algebra(text: str) -> State:
    m = re.fullmatch(rf"n={INT} c={INT} p=([0-3]) a=([0-9]{{3}}) t=(0|[1-9][0-9]*) k={INT} C1\^k=(\[\[[-0-9,\[\]]+)", text)
    if m is None:
        raise ValueError("algebra row rejected")
    n, c, p, a, t, k = int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4)), int(m.group(5)), int(m.group(6))
    if n != 4 * c + p or t != N_ADDR * p + a or m.group(7) != _matrix_text(C1_POWERS[k % 4]):
        raise ValueError("algebra row inconsistent")
    return State(n, a, k)


def geometry_from_ticks(t: int, t_ref: int) -> str:
    (x, y), (xr, yr) = table()[t], table()[t_ref]
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-1100 -1100 2200 2200" data-schema="{SCHEMA}">',
        f'<circle cx="0" cy="0" r="{RADIUS}" fill="none" stroke="black"/>',
        f'<line x1="{xr}" y1="{-yr}" x2="{x}" y2="{-y}" stroke="black"/>',
        f'<circle cx="{xr}" cy="{-yr}" r="12" fill="none" stroke="black"/>',
        f'<circle cx="{x}" cy="{-y}" r="12" fill="black"/>',
        "</svg>",
    ]) + "\n"


def geometry(s: State) -> str:
    return geometry_from_ticks(s.t, s.t_ref)


def decode_geometry(text: str) -> tuple[int, int]:
    m = re.search(rf'<line x1="{INT}" y1="{INT}" x2="{INT}" y2="{INT}" stroke="black"/>', text)
    if m is None:
        raise ValueError("geometry payload rejected")
    xr, yr, x, y = int(m.group(1)), -int(m.group(2)), int(m.group(3)), -int(m.group(4))
    index = {xy: t for t, xy in enumerate(table())}
    if (x, y) not in index or (xr, yr) not in index:
        raise ValueError("geometry point not in table")
    t, t_ref = index[(x, y)], index[(xr, yr)]
    if text != geometry_from_ticks(t, t_ref):
        raise ValueError("geometry payload not canonical")
    return t, t_ref


def _hue_milli(t: int) -> int:
    q, r = divmod(90000 * t, N_ADDR)
    return q + 1 if 2 * r > N_ADDR or (2 * r == N_ADDR and q % 2) else q


def colour_from(t: int, d: int) -> str:
    h = _hue_milli(t)
    return f"oklch(0.{900 - 150 * d:03d} 0.{40 * d:03d} {h // 1000}.{h % 1000:03d})"


def colour(s: State) -> str:
    return colour_from(s.t, s.d)


def decode_colour(text: str) -> tuple[int, int]:
    m = re.fullmatch(r"oklch\(0\.([0-9]{3}) 0\.([0-9]{3}) ([0-9]{1,3})\.([0-9]{3})\)", text)
    if m is None:
        raise ValueError("colour payload rejected")
    chroma = int(m.group(2))
    d = chroma // 40
    t = round(int(m.group(3) + m.group(4)) * N_ADDR / 90000)
    if chroma % 40 or d not in (0, 1, 2) or not 0 <= t < N_TICK or text != colour_from(t, d):
        raise ValueError("colour payload not canonical")
    return t, d


def _itok(x: int) -> str:
    return ("minus " if x < 0 else "") + str(abs(x))


def language(s: State) -> str:
    return f"carry {_itok(s.c)} quarter {QUARTERS[s.p]} address {s.a:03d} turn {_itok(s.k)}."


def decode_language(text: str) -> State:
    m = re.fullmatch(r"carry (minus )?(0|[1-9][0-9]*) quarter (north|east|south|west) address ([0-9]{3}) turn (minus )?(0|[1-9][0-9]*)\.", text)
    if m is None or (m.group(1) and m.group(2) == "0") or (m.group(5) and m.group(6) == "0"):
        raise ValueError("sentence rejected")
    c = -int(m.group(2)) if m.group(1) else int(m.group(2))
    k = -int(m.group(6)) if m.group(5) else int(m.group(6))
    return State(4 * c + QUARTERS.index(m.group(3)), int(m.group(4)), k)
