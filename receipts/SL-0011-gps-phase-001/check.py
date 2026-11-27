"""GPS-PHASE-001 check: stamps -> exact null-cone solve -> carrier state -> five readers and back. Prints the receipt text.
Standard library only; no bytecode written. Run: python3 receipts/SL-0011-gps-phase-001/check.py | diff - receipts/SL-0011-gps-phase-001/RESULTS.txt"""
from __future__ import annotations

import hashlib
import itertools
import sys
from decimal import ROUND_HALF_EVEN, Decimal
from fractions import Fraction
from math import isqrt
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gps as G  # noqa: E402

K = G.load_carrier()

# (label, reference quarter index n_ref, address a, bias k in quarter-epochs)
RECEIPTS = (
    ("R1 k=+1 carry", 3_999_999, 98, 1),
    ("R2 k=-2 behind", 4_000_001, 12, -2),
    ("R3 k=0 control", 4_000_000, 136, 0),
)


def fmt(q, places=3):
    d = Decimal(q.numerator) / Decimal(q.denominator) if isinstance(q, Fraction) else Decimal(q)
    return str(d.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_EVEN))


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def t_sys_for(n_ref: int, a: int) -> int:
    off = -(-a * G.QUARTER_NS // 137)      # smallest ns offset inside address a
    t = G.QUARTER_NS * n_ref + off
    assert (137 * (t % G.QUARTER_NS)) // G.QUARTER_NS == a
    return t


def verify_all(points, stamps, t_r):
    """Solve from the first four, then require exact null residual for all five and agreement of all four-subsets."""
    x, b = G.solve(points, stamps, t_r)
    for i in range(len(points)):
        if G.null_interval(points[i], stamps[i], t_r, x, b) != 0:
            raise ValueError("inconsistent: nonzero null interval on satellite %d" % i)
    for sub in itertools.combinations(range(len(points)), 4):
        xs, bs = G.solve([points[i] for i in sub], [stamps[i] for i in sub], t_r)
        if xs != x or bs != b:
            raise ValueError("inconsistent: four-subset %s disagrees" % (sub,))
    return x, b


def report() -> list[str]:
    out: list[str] = []
    ok = True
    P = out.append

    def line(label, cond, extra=""):
        nonlocal ok
        ok = ok and bool(cond)
        P(f"{'PASS' if cond else 'FAIL'} {label}" + (f" {extra}" if extra else ""))

    P("GPS-PHASE-001 check")
    P(f"unit nm/ns {G.C}; quarter {G.QUARTER_NS} ns; band {G.BAND_NM[0]}..{G.BAND_NM[1]} nm")
    P("")
    P("[geometry]")
    pts = G.sat_positions()
    for i, (quad, v, D) in enumerate(G.SATS):
        m, n, p, q = quad
        line(f"sat{i} integer null vector", D == m * m + n * n + p * p + q * q and v[0] ** 2 + v[1] ** 2 + v[2] ** 2 == D * D,
             f"D={D} ns, |s|={fmt(Fraction(G.norm2(pts[i]) and isqrt(G.norm2(pts[i])), 10**12), 1)} km")
    line("receiver in band", G.in_band(G.X_TRUE), f"|x|={fmt(Fraction(isqrt(G.norm2(G.X_TRUE)), 10**12), 3)} km")

    for label, n_ref, a, k in RECEIPTS:
        P("")
        P(f"[{label}]")
        t_sys = t_sys_for(n_ref, a)
        points, stamps, t_r = G.make_stamps(t_sys, k)
        P(f"t_sys {t_sys} ns; t_r {t_r} ns; stamps {list(stamps)}")
        x, b = verify_all(points, stamps, t_r)
        line("solved position equals declared receiver", x == G.X_TRUE and all(c.denominator == 1 for c in x))
        line("solved bias equals declared bias", b == k * G.QUARTER_NS, f"b={b} ns")
        cands = [G.roots([points[i] for i in sub], [stamps[i] for i in sub], t_r) for sub in itertools.combinations(range(5), 4)]
        rad = []
        for cs in cands:
            others = [c for c in cs if not G.in_band(c[0])]
            line("other root outside band", len(cs) == 2 and len(others) == 1)
            rad.append(isqrt(int(G.norm2(others[0][0]))) // 10**12)
        P(f"other-root radii km by subset {rad}")
        line("null interval zero, five satellites", all(G.null_interval(points[i], stamps[i], t_r, x, b) == 0 for i in range(5)))
        line("2x2 Hermitian determinant zero, five satellites", all(G.hermitian_det(points[i], stamps[i], t_r, x, b) == 0 for i in range(5)))
        line("range equals integer light time", all(isqrt(int(G.norm2(tuple(points[i][j] - x[j] for j in range(3))))) ** 2 ==
                                                      G.norm2(tuple(points[i][j] - x[j] for j in range(3))) and
                                                      isqrt(int(G.norm2(tuple(points[i][j] - x[j] for j in range(3))))) == G.C * G.SATS[i][2]
                                                      for i in range(5)))
        n, ad, kk = G.to_state(t_r, b)
        s = K.State(n, ad, kk)
        line("state equals declared (n,a,k)", (n, ad, kk) == (n_ref + k, a, k), f"n={n} a={ad} k={kk} n_ref={s.n_ref} t={s.t} t_ref={s.t_ref} d={s.d}")
        line("reference quarter from solved system time", (t_r - int(b)) // G.QUARTER_NS == s.n_ref == n_ref)
        raw = K.canonical_bytes(s)
        gl, al, lg = K.glyph(s), K.algebra(s), K.language(s)
        ge, co = K.geometry(s), K.colour(s)
        P("bytes    " + raw.decode("ascii").rstrip("\n"))
        P("algebra  " + al.strip().replace("\n", " | "))
        P("language " + lg)
        P("colour   " + co)
        P(f"glyph sha256 {sha(gl)}")
        P(f"geometry sha256 {sha(ge)}")
        line("bytes inverse", K.decode_bytes(raw) == s)
        line("glyph inverse", K.decode_glyph(gl) == s)
        line("algebra inverse", K.decode_algebra(al) == s)
        line("language inverse", K.decode_language(lg) == s)
        line("geometry inverse (t, t_ref)", K.decode_geometry(ge) == (s.t, s.t_ref))
        line("colour inverse (t, d)", K.decode_colour(co) == (s.t, s.d))
        line("decoded k equals metric-solved k", K.decode_language(lg).k == int(b) // G.QUARTER_NS)

    P("")
    P("[auxiliary rate row]")
    grav, vel, net = G.rate_offset_us_per_day()
    P(f"declared mu={G.MU} m3/s2, c={G.CMS} m/s, R_E={G.R_EARTH} m, r_sat={G.R_SAT} m, circular, no rotation")
    P(f"gravity {fmt(grav)} us/day; velocity {fmt(vel)} us/day; net {fmt(net)} us/day")
    line("net inside declared plausibility interval 38.0..39.0 us/day", 38 <= net <= 39)
    P(f"uncorrected, one quarter-epoch ({G.QUARTER_NS // 1000} us) accumulates in {fmt(Fraction(G.QUARTER_NS, 1000) / net, 2)} days")

    P("")
    P("[typed rejections]")
    base_pts, base_st, base_tr = G.make_stamps(t_sys_for(3_999_999, 98), 1)

    def rej(label, fn, expect):
        nonlocal ok
        try:
            fn()
        except ValueError as e:
            good = str(e).startswith(expect)
            ok = ok and good
            P(f"{'PASS' if good else 'FAIL'} reject {label}: {e}")
            return
        ok = False
        P(f"FAIL reject {label}: accepted")

    bad = list(base_st); bad[4] += 1
    rej("fifth stamp off by 1 ns", lambda: verify_all(base_pts, tuple(bad), base_tr), "inconsistent")
    bad = list(base_st); bad[1] += 1
    rej("second stamp off by 1 ns", lambda: verify_all(base_pts, tuple(bad), base_tr), "")
    bp = list(base_pts); bp[3] = (bp[3][0] + 1, bp[3][1], bp[3][2])
    rej("fourth position off by 1 nm", lambda: verify_all(tuple(bp), base_st, base_tr), "")
    rej("bias off by 1 ns", lambda: G.to_state(base_tr + 1, G.solve(base_pts, base_st, base_tr + 1)[1]), "bias is not a whole number")
    rej("band above the surface", lambda: G.solve(base_pts, base_st, base_tr, band=(6_400_000_000_000_000, 6_500_000_000_000_000)), "band rule selects 0")
    rej("band covering both roots", lambda: G.solve(base_pts, base_st, base_tr, band=(0, 10**17)), "band rule selects 2")
    dp = list(base_pts); dp[1] = dp[0]; ds = list(base_st); ds[1] = ds[0]
    rej("repeated satellite", lambda: G.solve(tuple(dp), tuple(ds), base_tr), "singular geometry")
    rej("three satellites", lambda: G.roots(base_pts[:3], base_st[:3], base_tr), "Bancroft needs exactly four")
    P("")
    P("RESULT PASS" if ok else "RESULT FAIL")
    return out


def main() -> int:
    a, b = report(), report()
    if a != b:
        print("NONDETERMINISTIC")
        return 1
    print("\n".join(a))
    return 0 if a[-1] == "RESULT PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
