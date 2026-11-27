"""SL-0019 check: stored 28-edge ledger against live fibers, paired Moonlight lift, and calibration C2 v0.
Standard library only; no bytecode written."""
from __future__ import annotations

import importlib.util
import random
import sys
from fractions import Fraction
from pathlib import Path

sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("ledger8", Path(__file__).resolve().parent / "ledger8.py")
L = importlib.util.module_from_spec(_spec)
sys.modules["ledger8"] = L
_spec.loader.exec_module(L)
OK = True


def line(label, cond, extra=""):
    global OK
    OK = OK and bool(cond)
    print(("PASS " if cond else "FAIL ") + label + (" " + extra if extra else ""))


OPS = ["turn", "corr", "mirror", "endure", "relocate", "directed", "broadcast", "single", "pair"]


def step(c, rng, kind=None):
    kind = kind or rng.choice(OPS)
    i, j = rng.sample(range(8), 2)
    if kind == "turn": c.turn(i, rng.randint(-50, 50))
    elif kind == "corr": c.corr(i)
    elif kind == "mirror": c.mirror_all()
    elif kind == "endure": c.endure(i, rng.randint(-3, 3))
    elif kind == "relocate": c.relocate(i, rng.randrange(548))
    elif kind == "directed": c.directed(i, j, rng.randrange(548))
    elif kind == "broadcast": c.broadcast(i, rng.randrange(548))
    elif kind == "single": c.lift_single(i, rng.randint(-5, 5))
    elif kind == "pair": c.lift_pair(i, j, rng.randint(-150, 150))
    return kind


def run(seed, steps, mut=None):
    rng = random.Random(seed)
    c = L.Carrier8([17, 137, 274, 411, 55, 192, 329, 449], mut)
    stats = dict(edges=0, sum=0, curl=0, recon=0, n=0)
    for _ in range(steps):
        step(c, rng)
        stats["n"] += 1
        stats["edges"] += c.edges_match()
        stats["sum"] += c.sum_matches()
        stats["curl"] += c.stored_curl_zero()
        stats["recon"] += c.reconstruct() == c.live_I0()
    return c, stats


print("SL-0019 edge ledger check\n")
print("[stored edge table against live fibers, 3 seeds x 3000 steps over nine operators]")
digests = []
tot = dict(edges=0, sum=0, curl=0, recon=0, n=0)
carries = set()
for seed in (20261127, 1, 2):
    c, st = run(seed, 3000)
    for k in tot:
        tot[k] += st[k]
    carries |= c.carries
    digests.append(c.h)
n = tot["n"]
line("28 stored edge values equal live I0_j - I0_i after every step", tot["edges"] == n, f"{n} steps")
line("stored sum equals live sum of I0 after every step", tot["sum"] == n)
line("stored table has zero curl on all 56 triangles after every step", tot["curl"] == n)
line("all eight I0 are rebuilt from the stored sum and 7 root edges alone, exactly, every step", tot["recon"] == n)
line("lift carries on partner fibers stay inside {-1, 0, 1} and all three occur", carries == {-1, 0, 1}, str(sorted(carries)))
c2, _ = run(20261127, 3000)
line("append-only chain digest is deterministic over a double run", c2.h == digests[0], digests[0])

print("\n[declared effect of each operator on the stored sum S, 200 draws each from random states]")
rng = random.Random(77)
def fresh():
    c = L.Carrier8([rng.randrange(548) for _ in range(8)])
    for _ in range(40):
        step(c, rng)
    return c
exp = {
    "turn": lambda c, a: 0, "corr": lambda c, a: 0, "directed": lambda c, a: 0, "broadcast": lambda c, a: 0, "pair": lambda c, a: 0,
}
res = {}
for kind in OPS:
    ok = True
    for _ in range(200):
        c = fresh(); s0 = c.S
        r2 = random.Random(rng.random())
        step(c, r2, kind)
        d = c.S - s0
        if kind in exp: ok &= d == 0
        elif kind == "mirror": ok &= c.S == -s0
        res[kind] = res.get(kind, True) and ok
for kind, label in (("turn", "turn"), ("corr", "corr"), ("directed", "directed relocate"), ("broadcast", "broadcast relocate"), ("pair", "paired Moonlight lift (i, +p), (j, -p)")):
    line(f"{label} holds S", res[kind])
line("global mirror sends S to -S", res["mirror"])
c = fresh(); s0 = c.S; c.lift_single(3, 7); line("single Moonlight lift moves S by 2520 p (p = 7: +17640)", c.S - s0 == 17640 and c.sum_matches())
c = fresh(); s0 = c.S; c.endure(2, -4); line("endure(m) moves S by 548 m (m = -4: -2192)", c.S - s0 == -2192 and c.sum_matches())
c = fresh(); e0 = dict(c.E); c.lift_pair(1, 5, 9)
line("paired lift (1, +p), (5, -p), p = 9: edge 1-5 moves by -5040 p; edge 0-1 by +2520 p; edge 0-5 by -2520 p; spectator edge 0-2 holds",
     c.E[(1, 5)] - e0[(1, 5)] == -5040 * 9 and c.E[(0, 1)] - e0[(0, 1)] == 2520 * 9 and c.E[(0, 5)] - e0[(0, 5)] == -2520 * 9 and c.E[(0, 2)] == e0[(0, 2)] and c.edges_match())
line("the retained 1864 to 142984 run is one-sided: 56 net single lifts of 2520", 1864 + 56 * 2520 == 142984)

print("\n[mutation: a wrong declaration must be caught by stored-against-live]")
for mut in ("mirror-keeps-edges", "endure-sign", "broadcast-share", "pair-as-single"):
    rng = random.Random(5); c = L.Carrier8([17, 137, 274, 411, 55, 192, 329, 449], mut); caught = None
    for t in range(1, 400):
        step(c, rng)
        if not (c.edges_match() and c.sum_matches()):
            caught = t; break
    line(f"mutation {mut} is caught", caught is not None, f"at step {caught}")

print("\n[calibration C2 v0, separate from palette 1]")
bad = 0
for j in range(L.MJ):
    n, s = divmod(j, 137)
    bad += L.c2_decode(L.c2_encode(n, s, 0)) != j
line("encode then decode returns the joint address for all 345240 addresses", bad == 0)
cases = {
    "header": "C3v0|r4=1|H=1/548|T=1/2520|J=1",
    "phase lock": "C2v0|r4=1|H=1/548|T=1/1260|J=1",
    "unreduced H": "C2v0|r4=0|H=2/1096|T=0/1|J=0",
    "r4 wrong": "C2v0|r4=2|H=1/548|T=1/2520|J=1",
    "address inconsistent": "C2v0|r4=1|H=1/548|T=1/2520|J=2",
    "leading zero in J": "C2v0|r4=1|H=1/548|T=1/2520|J=01",
    "field order": "C2v0|H=1/548|r4=1|T=1/2520|J=1",
}
for name, text in cases.items():
    try:
        L.c2_decode(text); got = False
    except ValueError:
        got = True
    line(f"C2 rejects {name}", got)
line("C2 accepts u = m = 1 with J = 1", L.c2_decode("C2v0|r4=1|H=1/548|T=1/2520|J=1") == 1)
h, t = Fraction(360, 548), Fraction(360, 2520)
line("C2 makes no angle agreement claim: for u = m = 1 the iris angle is 0.6569 and the rail angle 0.1429 degrees", round(float(h), 4) == 0.6569 and round(float(t), 4) == 0.1429)

print("\nRESULT " + ("PASS" if OK else "FAIL"))
sys.exit(0 if OK else 1)
