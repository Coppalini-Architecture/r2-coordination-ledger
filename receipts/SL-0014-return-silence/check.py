"""RETURN-SILENCE-001 check: the return flow Corr(n,a,k) = (n-k, a, 0), its zero-residual fixed points, and the pi-frame readout.
Run: python3 receipts/SL-0014-return-silence/check.py | diff - receipts/SL-0014-return-silence/RESULTS.txt
Standard library only; imports the SL-0010 carrier, the SL-0011 solver and the SL-0013 representation by path."""
from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent


def load(name: str, rel: str):
    path = HERE.parent / rel
    spec = importlib.util.spec_from_file_location(name, path)
    mod = sys.modules.get(name) or importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    if not getattr(mod, "_loaded", False):
        spec.loader.exec_module(mod)
        mod._loaded = True
    return mod


K = load("sl0010_carrier", "SL-0010-phase-carrier-001/carrier.py")
G = load("sl0011_gps", "SL-0011-gps-phase-001/gps.py")
sys.path.insert(0, str(HERE.parent / "SL-0013-turn-representation"))
R = load("sl0013_rep", "SL-0013-turn-representation/rep.py")

RECEIPTS = ((3_999_999, 98, 1), (4_000_001, 12, -2), (4_000_000, 136, 0))   # (n_ref, a, k) as in SL-0011


def corr(s):
    """Return flow: remove the carried turn. (n, a, k) -> (n - k, a, 0)."""
    return K.State(s.n - s.k, s.a, 0)


def phi_pi(u: int) -> int:
    """Pi-frame readout: u mod 274, i.e. (q mod 2, s). Invariant under rho(C1^2) = rho(-I): u -> u + 274."""
    if type(u) is not int or not 0 <= u < 548:
        raise ValueError("tick out of range")
    return u % 274


def chroma(s) -> str:
    return re.fullmatch(r"oklch\((\S+) (\S+) (\S+)\)", K.colour(s)).group(2)


def lightness(s) -> str:
    return re.fullmatch(r"oklch\((\S+) (\S+) (\S+)\)", K.colour(s)).group(1)


def t_sys_for(n_ref: int, a: int) -> int:
    t = G.QUARTER_NS * n_ref + (-(-a * G.QUARTER_NS // 137))
    assert (137 * (t % G.QUARTER_NS)) // G.QUARTER_NS == a
    return t


def report() -> list[str]:
    out, ok = [], True
    P = out.append

    def line(label, cond, extra=""):
        nonlocal ok
        ok = ok and bool(cond)
        P(f"{'PASS' if cond else 'FAIL'} {label}" + (f" {extra}" if extra else ""))

    states = [K.State(4 * c + p, a, k) for c in (-1, 0, 5) for p in range(4) for a in range(137) for k in range(-4, 5)]
    P("RETURN-SILENCE-001 check")
    P("")
    P("[return flow on the carrier]")
    line("Corr is idempotent: Corr(Corr(s)) = Corr(s)", all(corr(corr(s)) == corr(s) for s in states), f"{len(states)} states")
    line("fixed points of Corr are exactly k = 0", all((corr(s) == s) == (s.k == 0) for s in states))
    line("Corr is the turn rho(C1^(-k)): it carries the tick t to t_ref", all(R.rho_c1_power(-s.k)[s.t] == s.t_ref == corr(s).t for s in states))
    line("Corr keeps the address a and the reference quarter n_ref", all(corr(s).a == s.a and corr(s).n == s.n_ref for s in states))
    line("colour after Corr: chroma 0.000 and lightness 0.900, every state", all(chroma(corr(s)) == "0.000" and lightness(corr(s)) == "0.900" for s in states))
    line("chroma before Corr is 0.000 exactly when k = 0 mod 4", all((chroma(s) == "0.000") == (s.k % 4 == 0) for s in states))

    P("")
    P("[zero-residual return on the GPS fixture]")
    for n_ref, a, k in RECEIPTS:
        pts, st, t_r = G.make_stamps(t_sys_for(n_ref, a), k)
        x, b = G.solve(pts, st, t_r)
        n, ad, kk = G.to_state(t_r, b)
        s = K.State(n, ad, kk)
        t_r2 = t_r - int(b)                                    # corrected reading
        x2, b2 = G.solve(pts, st, t_r2)
        s2 = K.State(*G.to_state(t_r2, b2))
        t_r3 = t_r2 - int(b2)
        x3, b3 = G.solve(pts, st, t_r3)
        line(f"k={k}: null interval zero before and after correction", all(G.null_interval(pts[i], st[i], t_r, x, b) == 0 and
                                                                           G.null_interval(pts[i], st[i], t_r2, x2, b2) == 0 for i in range(5)))
        line(f"k={k}: corrected reading re-solves to b = 0 and the same x", b2 == 0 and x2 == x)
        line(f"k={k}: second correction changes nothing", t_r3 == t_r2 and b3 == 0 and x3 == x)
        line(f"k={k}: corrected solve state equals Corr of the raw state", s2 == corr(s), f"n={s2.n} a={s2.a} k={s2.k}")
        wrong = G.solve(pts, st, t_r - (int(b) + G.QUARTER_NS))[1]
        line(f"k={k}: a wrong correction (one quarter off) leaves b != 0", wrong != 0, f"b={wrong} ns")

    P("")
    P("[pi-frame readout]")
    U = R.c1_power(2)
    line("C1^2 = -I and rho(C1^2) = tau^2 (u -> u + 274)", U == ((-1, 0), (0, -1)) and R.rho_c1_power(2) == tuple((u + 274) % 548 for u in range(548)))
    Q = ((1, 1), (1, 0)); Gm = ((-2, 1), (1, 2))
    line("-I conjugation leaves C1, Q and G unchanged", all(R.mmul(U, R.mmul(M, U)) == M for M in (R.C1, Q, Gm)))
    tab = K.table()
    line("pt(u + 274) = -pt(u): a pi turn is the antipode, 548 ticks", all(tab[(u + 274) % 548] == (-tab[u][0], -tab[u][1]) for u in range(548)))
    line("readout u mod 274 = (q mod 2, s), 548 ticks", all(phi_pi(u) == 137 * ((u // 137) % 2) + u % 137 for u in range(548)))
    lines = {frozenset((tab[u], (-tab[u][0], -tab[u][1]))) for u in range(548)}
    line("274 readout values = 274 root lines through the origin", len({phi_pi(u) for u in range(548)}) == 274 == len(lines))
    line("readout is invariant under rho(C1^2) and separates its orbits", all(phi_pi((u + 274) % 548) == phi_pi(u) for u in range(548)) and
         all((phi_pi(u) == phi_pi(v)) == (v in (u, (u + 274) % 548)) for u in range(548) for v in range(548)))
    line("readout of t and t_ref agree exactly when k is even", all((phi_pi(s.t) == phi_pi(s.t_ref)) == (s.k % 2 == 0) for s in states), f"{len(states)} states")
    pts, st, t_r = G.make_stamps(t_sys_for(4_000_001, 12), -2)
    s = K.State(*G.to_state(t_r, G.solve(pts, st, t_r)[1]))
    line("R2 (k=-2, the pi turn): chord is a diameter and the readout is carried", tab[s.t_ref] == (-tab[s.t][0], -tab[s.t][1]) and phi_pi(s.t) == phi_pi(s.t_ref),
         f"u={s.t} u_ref={s.t_ref} readout={phi_pi(s.t)} d={s.d}")

    P("")
    P("[typed rejections]")

    def rej(label, fn):
        nonlocal ok
        try:
            fn()
        except (ValueError, AssertionError) as e:
            P(f"PASS reject {label}: {type(e).__name__}")
            return
        ok = False
        P(f"FAIL reject {label}: accepted")

    rej("Corr on a non-int turn", lambda: corr(K.State(1, 0, 1.0)))
    rej("readout of tick 548", lambda: phi_pi(548))
    rej("readout of tick -1", lambda: phi_pi(-1))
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
