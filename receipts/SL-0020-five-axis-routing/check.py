"""SL-0020 check: five-axis CRT addressing, pure-lift axes, wrap of the o8 and s axes, mirror on r4, balanced routing.
Standard library only; no bytecode written."""
from __future__ import annotations

import importlib.util
import math
import random
import sys
from pathlib import Path

sys.dont_write_bytecode = True
_sp = importlib.util.spec_from_file_location("router", Path(__file__).resolve().parent / "router.py")
R = importlib.util.module_from_spec(_sp)
sys.modules["router"] = R
_sp.loader.exec_module(R)
OK = True
MJ = R.MJ


def line(label, cond, extra=""):
    global OK
    OK = OK and bool(cond)
    print(("PASS " if cond else "FAIL ") + label + (" " + extra if extra else ""))


print("SL-0020 five-axis addressing and routing check\n")
print("[the five-axis reader]")
mods = list(R.AXES.values())
line("345240 = 8 x 137 x 9 x 5 x 7, pairwise coprime", math.prod(mods) == MJ and all(math.gcd(a, b) == 1 for i, a in enumerate(mods) for b in mods[i + 1:]))
line("2520 = 8 x 9 x 5 x 7 and 548 = 4 x 137, so m2 reads (o8, h9, h5, h7) and u reads (r4, s)", math.prod([8, 9, 5, 7]) == 2520 and 4 * 137 == 548)
seen = {R.coords(x) for x in range(MJ)}
line("X mod 345240 maps onto the five coordinates one-to-one", len(seen) == MJ, f"{len(seen)} distinct tuples")
E = {a: R.idempotent(a) for a in R.AXES}
line("idempotents E_o8 = 129465, E_s = 83160, E_h9 = 548(350), E_h5 = 548(252), E_h7 = 548(270)",
     E == {"o8": 129465, "s": 83160, "h9": 548 * 350, "h5": 548 * 252, "h7": 548 * 270}, str(E))
line("each E is 1 on its own axis and 0 on the other four", all(R.coords(E[a]) == tuple(1 if b == a else 0 for b in R.AXES) for a in R.AXES))
line("the five idempotents are orthogonal, square to themselves and sum to 1 mod 345240",
     all(E[a] * E[b] % MJ == (E[a] if a == b else 0) for a in E for b in E) and sum(E.values()) % MJ == 1)
line("X is rebuilt from its five coordinates by sum of x_a E_a, for all 345240 values", all(sum(c * E[a] for c, a in zip(R.coords(x), R.AXES)) % MJ == x for x in range(MJ)))
line("the s axis is the iris sector: X mod 137 = s for every (n, s)", all((137 * n + s) % 137 == s for n in range(-3, 4) for s in range(137)))

print("\n[pure-lift axes hold the visible 548-address]")
line("E_h9, E_h5, E_h7 are multiples of 548 (lift 350, 252, 270)", all(E[a] % 548 == 0 for a in ("h9", "h5", "h7")) and [E[a] // 548 for a in ("h9", "h5", "h7")] == [350, 252, 270])
line("shift by t E_h leaves u = X mod 548 fixed for every start and t in -3..3",
     all((x + t * E[a]) % 548 == x % 548 for a in ("h9", "h5", "h7") for x in range(0, 548, 7) for t in range(-3, 4)))
line("E_o8 and E_s are not multiples of 548 (they move u): u shifts by +137 and -137 mod 548", E["o8"] % 548 == 137 and E["s"] % 548 == 412)

print("\n[wrap of the o8 and s axes, exhaustive over the 548 starting addresses]")
for a, want in (("o8", {236, 237}), ("s", {151, 152})):
    got = {(x + E[a]) // 548 - x // 548 for x in range(548)}
    line(f"shift_X(E_{a}) changes the lift by {sorted(want)} depending on visible wrap", got == want, f"observed {sorted(got)}")
def _seed(n, s, k):
    e = R.Router8([0] * 8)
    e.f[0].n, e.f[0].s, e.f[0].k = n, s, k
    return e


def _o8_vs_turn():
    ok = True
    for n in range(-4, 5):
        for s in range(0, 137, 9):
            a, b = _seed(n, s, 5), _seed(n, s, 5)
            a.shift_single(0, E["o8"]); b.turn(0, 1)
            ok &= (a.f[0].u - b.f[0].u) % 548 == 0 and a.f[0].k == 5 and b.f[0].k == 6 and a.f[0].I0 != b.f[0].I0
    return ok


def _s_axis_step():
    ok = True
    for n in range(-4, 5):
        for s in range(0, 137, 9):
            a = _seed(n, s, 5); u0 = a.f[0].u
            a.shift_single(0, E["s"])
            ok &= (a.f[0].u - u0) % 548 == 412 and a.f[0].k == 5
    return ok


line("shift_X(E_o8) gives the same visible u as turn(1) but holds k and moves I0, where turn(1) raises k and holds I0", _o8_vs_turn())
line("shift_X(E_s) moves u by -137 mod 548 (the inverse quarter step) with k held", _s_axis_step())

print("\n[mirror on the shared channel]")
line("mirror sends r4 = X mod 4 to -r4: 0 and 2 hold, 1 and 3 swap", [(-r) % 4 for r in range(4)] == [0, 3, 2, 1])
line("X mod 8, mod 9, mod 5, mod 7 each go to the negative residue", all(R.coords((-x) % MJ) == tuple((-c) % m for c, m in zip(R.coords(x), R.AXES.values())) for x in range(0, MJ, 11)))
def _mirror_r4():
    ok = True
    for n in range(-8, 9):
        for s in range(137):
            f = R.L.Fiber(n, s, 3); x = f.X; f.mirror()
            ok &= f.X == -x and f.X % 4 == (-x) % 4 and f.k == -3
    return ok
line("the SL-0017 mirror on (n, s, k) sends X to -X and r4 to -r4 for every s", _mirror_r4())

print("\n[balanced paired-X routing on the stored edge ledger, k not held at zero]")
rng = random.Random(20261127)
c = R.Router8([17, 137, 274, 411, 55, 192, 329, 449])
for i in range(8):
    c.f[i].k = rng.randint(-20, 20)
c.E = {(i, j): c.f[j].I0 - c.f[i].I0 for i, j in R.L.PAIRS}; c.S = sum(c.live_I0())
S0, mirrors, axes_used, kinds = c.S, 0, set(), set()
ok_edges = ok_sum = ok_recon = ok_curl = True
steps = 3000
for _ in range(steps):
    kind = rng.choice(["turn", "corr", "mirror", "route", "route", "route"])
    i, j = rng.sample(range(8), 2)
    if kind == "turn": c.turn(i, rng.randint(-9, 9))
    elif kind == "corr": c.corr(i)
    elif kind == "mirror": c.mirror_all(); mirrors += 1
    else:
        ax = rng.choice(list(R.AXES)); axes_used.add(ax); c.route(i, j, ax, rng.randint(-4, 4))
    kinds.add(kind)
    ok_edges &= c.edges_match(); ok_sum &= c.S == (S0 if mirrors % 2 == 0 else -S0) and c.sum_matches()
    ok_recon &= c.reconstruct() == c.live_I0(); ok_curl &= c.stored_curl_zero()
line("stored edges equal live edges after every step", ok_edges, f"{steps} steps, {mirrors} mirrors")
line("sum of I0 equals (-1)^mirrors times its start value after every step: balanced routing holds S", ok_sum)
line("all eight I0 rebuild from the stored sum and root edges every step", ok_recon)
line("stored table has zero curl every step", ok_curl)
line("all five axes, turn, corr, mirror and route were exercised with k nonzero", axes_used == set(R.AXES) and kinds == {"turn", "corr", "mirror", "route"} and any(f.k for f in c.f))

print("\n[one-sided drift and the derived curl check]")
d = R.Router8([17, 137, 274, 411, 55, 192, 329, 449]); s0 = d.S
d.shift_single(3, 548 * 5 + 11)
derived = {(i, j): d.f[j].I0 - d.f[i].I0 for i, j in R.L.PAIRS}
tree = {j: derived[(0, j)] for j in range(1, 8)}
derived_ok = all(derived[(i, j)] == tree[j] - tree[i] for i in range(1, 8) for j in range(i + 1, 8))
line("an unbalanced one-node shift moves the sum by exactly the shift", d.S - s0 == 548 * 5 + 11 and d.sum_matches())
line("a curl check that rebuilds edges from live I0 still passes after the drift (it is an identity)", derived_ok)
e = R.Router8([17, 137, 274, 411, 55, 192, 329, 449]); se = e.S; e.route(1, 6, "h7", 3)
line("route(1, 6, h7, 3) holds S while shift_single moved it above", e.S == se and e.sum_matches())

print("\nRESULT " + ("PASS" if OK else "FAIL"))
sys.exit(0 if OK else 1)
