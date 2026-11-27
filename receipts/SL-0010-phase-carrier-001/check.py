#!/usr/bin/env python3
"""Check PHASE-CARRIER-001: exact identities, the coordinate table, ten fixtures through five readers and back, the retained-lift pair test, and typed rejections.

Usage: python3 receipts/SL-0010-phase-carrier-001/check.py
Prints a deterministic report; exit 0 when every check holds, 1 otherwise. Standard library only."""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import carrier as K  # noqa: E402

FIXTURES = [
    ("F01", 0, 0, 0), ("F02", 1, 71, 1), ("F03", -1, 136, -1), ("F04", 2, 0, 2), ("F05", 6, 0, 2),
    ("F06", -2, 0, 2), ("F07", 4003, 136, 3), ("F08", 4, 68, 4), ("F09", -5, 1, -3), ("F10", 3, 136, 0),
]
failures: list[str] = []


def expect(ok: bool, label: str) -> str:
    if not ok:
        failures.append(label)
    return "ok" if ok else "FAIL"


def mul(a, b):
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(2)) for j in range(2)) for i in range(2))


def scale(a, s):
    return tuple(tuple(s * v for v in row) for row in a)


def identities(out: list[str]) -> None:
    I, C1, PI_, Q = ((1, 0), (0, 1)), ((0, -1), (1, 0)), ((1, 0), (0, -1)), ((1, 1), (1, 0))
    G = tuple(tuple(mul(C1, Q)[i][j] - mul(Q, C1)[i][j] for j in range(2)) for i in range(2))
    Q2 = mul(Q, Q)
    Q2inv = ((1, -1), (-1, 2))
    C1inv = ((0, 1), (-1, 0))
    rows = [
        ("C1^2 = -I", mul(C1, C1) == scale(I, -1)),
        ("C1^4 = I", mul(mul(C1, C1), mul(C1, C1)) == I),
        ("Pi C1 Pi = C1^-1", mul(mul(PI_, C1), PI_) == C1inv),
        ("Q^2 = Q + I", Q2 == tuple(tuple(Q[i][j] + I[i][j] for j in range(2)) for i in range(2))),
        ("G = [C1,Q] = [[-2,1],[1,2]]", G == ((-2, 1), (1, 2))),
        ("G^2 = 5 I (so H = G/sqrt5 has H^2 = I)", mul(G, G) == scale(I, 5)),
        ("Q^2 * (Q^2)^-1 = I and det Q^2 = 1", mul(Q2, Q2inv) == I and Q2[0][0] * Q2[1][1] - Q2[0][1] * Q2[1][0] == 1),
        ("G Q^2 G = 5 (Q^2)^-1, i.e. H Q^2 H = (Q^2)^-1", mul(mul(G, Q2), G) == scale(Q2inv, 5)),
        ("G C1 G = 5 C1^-1, i.e. H C1 H = C1^-1", mul(mul(G, C1), G) == scale(C1inv, 5)),
        ("G Q G = -5 Q^-1, i.e. H Q H = -Q^-1 (not Q^-1)", mul(mul(G, Q), G) == scale(((0, 1), (1, -1)), -5)),
    ]
    out.append("# exact identities (integer matrices; H = G/sqrt5 enters only through G.G = 5I)")
    out += [f"{label}: {expect(ok, label)}" for label, ok in rows]
    for n in (-9, -5, -4, -1, 0, 3, 4, 7):
        out.append(f"n={n}: c={n // 4} p={n % 4} 4c+p={4 * (n // 4) + n % 4}: {expect(4 * (n // 4) + n % 4 == n and 0 <= n % 4 < 4, f'lift split {n}')}")
    out.append("")


def table_checks(out: list[str]) -> None:
    t = K.table()
    text = "".join(f"{i} {x} {y}\n" for i, (x, y) in enumerate(t))
    out.append("# coordinate table (integer, radius 1000, Decimal series, round half even)")
    out.append(f"entries: {len(t)}: {expect(len(t) == K.N_TICK, 'table length')}")
    out.append(f"sha256: {hashlib.sha256(text.encode('ascii')).hexdigest()}")
    axes = (t[0], t[137], t[274], t[411]) == ((1000, 0), (0, 1000), (-1000, 0), (0, -1000))
    out.append(f"axis points exact: {expect(axes, 'axis points')}")
    quarter = all(t[(i + 137) % 548] == (-t[i][1], t[i][0]) for i in range(548))
    out.append(f"quarter-turn symmetry (x,y) -> (-y,x) at +137 ticks, all 548: {expect(quarter, 'quarter symmetry')}")
    mirror = all(t[(548 - i) % 548] == (t[i][0], -t[i][1]) for i in range(548))
    out.append(f"mirror symmetry (x,y) -> (x,-y) at -t, all 548: {expect(mirror, 'mirror symmetry')}")
    out.append(f"points distinct: {expect(len(set(t)) == 548, 'points distinct')}")
    out.append(f"points on radius within 1 unit: {expect(all(abs(x * x + y * y - 10 ** 6) <= 2000 for x, y in t), 'radius')}")
    out.append("")


def render_fixtures(out: list[str]) -> dict[str, K.State]:
    states = {}
    out.append("# fixtures")
    for name, n, a, k in FIXTURES:
        s = K.State(n, a, k)
        states[name] = s
        raw, g, al, geo, col, lang = K.canonical_bytes(s), K.glyph(s), K.algebra(s), K.geometry(s), K.colour(s), K.language(s)
        again = (K.canonical_bytes(s), K.glyph(s), K.algebra(s), K.geometry(s), K.colour(s), K.language(s))
        out.append(f"== {name} n={n} a={a} k={k}")
        out.append(f"derived: c={s.c} p={s.p} t={s.t} d={s.d} n_ref={s.n_ref} c_ref={s.c_ref} p_ref={s.p_ref} t_ref={s.t_ref}")
        out.append("bytes: " + raw.decode("ascii").rstrip("\n"))
        out.append("glyph:")
        out += ["  " + l for l in g.rstrip("\n").split("\n")]
        out.append("algebra: " + al)
        out.append("geometry:")
        out += ["  " + l for l in geo.rstrip("\n").split("\n")]
        out.append("colour: " + col)
        out.append("language: " + lang)
        ascii_only = all(x.isascii() for x in (raw.decode("ascii"), g, al, geo, col, lang))
        res = [
            f"deterministic={expect(again == (raw, g, al, geo, col, lang), name + ' deterministic')}",
            f"ascii={expect(ascii_only, name + ' ascii')}",
            f"bytes={expect(K.decode_bytes(raw) == s, name + ' bytes')}",
            f"glyph={expect(K.decode_glyph(g) == s, name + ' glyph')}",
            f"algebra={expect(K.decode_algebra(al) == s, name + ' algebra')}",
            f"language={expect(K.decode_language(lang) == s, name + ' language')}",
            f"geometry={expect(K.decode_geometry(geo) == (s.t, s.t_ref), name + ' geometry')}",
            f"colour={expect(K.decode_colour(col) == (s.t, s.d), name + ' colour')}",
        ]
        out.append("round trips: " + " ".join(res))
        out.append("")
    return states


def pair_test(out: list[str], states: dict[str, K.State]) -> None:
    out.append("# retained lift: F04, F05, F06 share p=2, a=0, k=2 and differ only in c")
    trio = [states["F04"], states["F05"], states["F06"]]
    out.append(f"lifts c: {[s.c for s in trio]}; shared tick t: {sorted({s.t for s in trio})}")
    readers = {"geometry": K.geometry, "colour": K.colour, "glyph": K.glyph, "algebra": K.algebra, "language": K.language, "bytes": lambda s: K.canonical_bytes(s)}
    for label, fn in readers.items():
        distinct = len({fn(s) for s in trio})
        want = 1 if label in ("geometry", "colour") else 3
        out.append(f"{label}: {distinct} distinct payload(s) over 3 states: {expect(distinct == want, 'pair ' + label)}")
    out.append("")


def rejections(out: list[str]) -> None:
    good = K.canonical_bytes(K.State(1, 71, 1)).decode("ascii")
    cases = [
        ("bytes: plus sign", lambda: K.decode_bytes(good.replace("n=1", "n=+1").encode())),
        ("bytes: leading zero", lambda: K.decode_bytes(good.replace("n=1", "n=01").encode())),
        ("bytes: address 137", lambda: K.decode_bytes(good.replace("a=071", "a=137").encode())),
        ("bytes: palette 2", lambda: K.decode_bytes(good.replace("palette=1", "palette=2").encode())),
        ("bytes: Arabic-Indic lift digit", lambda: K.decode_bytes(good.replace("n=1", "n=\u0661").encode("utf-8"))),
        ("language: minus zero", lambda: K.decode_language("carry minus 0 quarter north address 000 turn 0.")),
        ("language: unknown quarter", lambda: K.decode_language("carry 0 quarter up address 000 turn 0.")),
        ("language: two cells", lambda: K.decode_glyph(K.glyph(K.State(1, 71, 1)).replace("....", "#...", 1))),
        ("algebra: matrix mismatch", lambda: K.decode_algebra(K.algebra(K.State(1, 71, 1)).replace("[[0,-1],[1,0]]", "[[1,0],[0,1]]"))),
        ("algebra: t mismatch", lambda: K.decode_algebra(K.algebra(K.State(1, 71, 1)).replace("t=208", "t=209"))),
        ("colour: off-grid chroma", lambda: K.decode_colour("oklch(0.900 0.010 0.000)")),
        ("geometry: point off table", lambda: K.decode_geometry(K.geometry(K.State(1, 71, 1)).replace('x2="', 'x2="1', 1))),
    ]
    out.append("# typed rejections (each must raise ValueError)")
    for label, fn in cases:
        try:
            fn()
            got = False
        except ValueError:
            got = True
        except Exception as exc:  # any other type is a failure
            got = False
            label += f" [{type(exc).__name__}]"
        out.append(f"{label}: {expect(got, 'reject ' + label)}")
    out.append("")


def main() -> int:
    out = ["PHASE-CARRIER-001 check", ""]
    identities(out)
    table_checks(out)
    states = render_fixtures(out)
    pair_test(out, states)
    rejections(out)
    out.append(f"RESULT {'PASS' if not failures else 'FAIL'}" + ("" if not failures else ": " + "; ".join(failures)))
    print("\n".join(out))
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
