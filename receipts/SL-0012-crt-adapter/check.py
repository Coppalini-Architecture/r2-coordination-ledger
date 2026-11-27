"""PHASE-CARRIER-CRT-ADAPTER check. Run: python3 receipts/SL-0012-crt-adapter/check.py | diff - receipts/SL-0012-crt-adapter/RESULTS.txt"""
from __future__ import annotations

import sys
from math import gcd
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import adapter as A  # noqa: E402

K = A.K


def cycles(perm):
    seen, out = set(), []
    for s in range(len(perm)):
        if s in seen:
            continue
        n, x = 0, s
        while x not in seen:
            seen.add(x); x = perm[x]; n += 1
        out.append(n)
    return sorted(out)


def report() -> list[str]:
    out, ok = [], True
    P = out.append

    def line(label, cond, extra=""):
        nonlocal ok
        ok = ok and bool(cond)
        P(f"{'PASS' if cond else 'FAIL'} {label}" + (f" {extra}" if extra else ""))

    P("PHASE-CARRIER-CRT-ADAPTER check")
    P("")
    P("[maps]")
    pairs = [(q, s) for q in range(4) for s in range(137)]
    line("gcd(4,137)=1", gcd(4, 137) == 1, "so Z548 = Z4 x Z137")
    rows = [A.row_from_qs(q, s) for q, s in pairs]
    crts = [A.crt_from_qs(q, s) for q, s in pairs]
    line("row map is a bijection onto 0..547", sorted(rows) == list(range(548)))
    line("CRT map is a bijection onto 0..547", sorted(crts) == list(range(548)))
    line("A mod 4 = q and A mod 137 = s, 548 pairs", all(a % 4 == q and a % 137 == s for (q, s), a in zip(pairs, crts)))
    line("formula equals textbook CRT, 548 pairs", all(A.crt_independent(q, s) == a for (q, s), a in zip(pairs, crts)))
    line("(q,s) -> row -> (q,s), 548 pairs", all(A.qs_from_row(A.row_from_qs(q, s)) == (q, s) for q, s in pairs))
    line("(q,s) -> CRT -> (q,s), 548 pairs", all(A.qs_from_crt(A.crt_from_qs(q, s)) == (q, s) for q, s in pairs))
    line("row -> CRT -> row, 548 ticks", all(A.row_from_crt(A.crt_from_row(u)) == u for u in range(548)))
    line("CRT -> row -> CRT, 548 addresses", all(A.crt_from_row(A.row_from_crt(a)) == a for a in range(548)))
    sigma = [A.crt_from_row(u) for u in range(548)]
    fixed = [u for u in range(548) if sigma[u] == u]
    cyc = cycles(sigma)
    P(f"permutation row->CRT: fixed points {len(fixed)}, first {fixed[:8]}, cycle count {len(cyc)}, cycle lengths {sorted(set(cyc))}")
    P(f"example: (q=0,s=0) u=0 A=0; (q=0,s=1) u=1 A={A.crt_from_qs(0,1)}; (q=3,s=0) u=411 A={A.crt_from_qs(3,0)}; (q=1,s=136) u={A.row_from_qs(1,136)} A={A.crt_from_qs(1,136)}")

    P("")
    P("[turn equivariance]")
    line("quarter turn is +137 in both orderings, 548 ticks", all(A.qs_from_row((u + 137) % 548) == ((A.qs_from_row(u)[0] + 1) % 4, A.qs_from_row(u)[1]) and
                                                                  A.qs_from_crt((a + 137) % 548) == ((A.qs_from_crt(a)[0] + 1) % 4, A.qs_from_crt(a)[1])
                                                                  for u, a in zip(range(548), sigma)))
    line("row->CRT commutes with +137, 548 ticks", all(sigma[(u + 137) % 548] == (sigma[u] + 137) % 548 for u in range(548)))
    line("CRT +1 advances q by one, 548 addresses", all(
        A.qs_from_crt((a + 1) % 548)[0] == (A.qs_from_crt(a)[0] + 1) % 4 for a in range(548)))
    line("row +1 keeps q inside a sector run, 548 ticks", all(
        (A.qs_from_row((u + 1) % 548)[0] == A.qs_from_row(u)[0]) == (A.qs_from_row(u)[1] != 136) for u in range(548)))
    line("A = u + 137 ((-s) mod 4) mod 548: the adapter is the turn C1^(-s), 548 ticks", all(
        sigma[u] == (u + 137 * ((-(u % 137)) % 4)) % 548 for u in range(548)))
    line("fixed points are exactly s = 0 mod 4", fixed == [u for u in range(548) if (u % 137) % 4 == 0])

    P("")
    P("[readers over the carrier]")
    n_states = n_same = 0
    all_ok = True
    for c in (-1, 0, 5):
        for p in range(4):
            for a in range(137):
                for k in range(-4, 5):
                    s = K.State(4 * c + p, a, k)
                    n_states += 1
                    row_g, crt_g = K.geometry(s), A.geometry_crt(s)
                    if K.decode_geometry(row_g) != (s.t, s.t_ref) or A.decode_geometry_crt(crt_g) != (s.t, s.t_ref):
                        all_ok = False
                    if (A.qs_from_row(s.t)[1], A.qs_from_row(s.t_ref)[1]) != (a, a):
                        all_ok = False
                    n_same += row_g == crt_g
    line("both geometry readers return (t, t_ref) through their inverse", all_ok, f"{n_states} states: 3 lift bands x 548 ticks x 9 turns")
    P(f"states whose two geometry payloads coincide: {n_same} of {n_states}")
    pair = [K.State(2, 0, 2), K.State(6, 0, 2), K.State(-2, 0, 2)]
    line("retained-lift pair F04/F05/F06: equal CRT payload, distinct bytes",
         len({A.geometry_crt(s) for s in pair}) == 1 and len({K.canonical_bytes(s) for s in pair}) == 3)
    s = K.State(4_000_000, 98, 1)
    P(f"R1 of SL-0011: n={s.n} a(s)={s.a} q={s.p} k={s.k}; u={s.t} u_ref={s.t_ref}; A={A.crt_from_row(s.t)} A_ref={A.crt_from_row(s.t_ref)}")

    P("")
    P("[typed rejections]")

    def rej(label, fn):
        nonlocal ok
        try:
            fn()
        except ValueError as e:
            P(f"PASS reject {label}: {e}")
            return
        ok = False
        P(f"FAIL reject {label}: accepted")

    rej("q = 4", lambda: A.crt_from_qs(4, 0))
    rej("s = 137", lambda: A.crt_from_qs(0, 137))
    rej("A = 548", lambda: A.qs_from_crt(548))
    rej("u = -1", lambda: A.qs_from_row(-1))
    rej("bool as q", lambda: A.crt_from_qs(True, 0))
    rej("geometry text not canonical", lambda: A.decode_geometry_crt(A.geometry_crt(K.State(1, 5, 0)).replace("r=\"12\"", "r=\"13\"", 1)))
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
