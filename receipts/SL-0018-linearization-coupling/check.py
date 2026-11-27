"""SL-0018 check: the linearising coordinate X = 137n + s, the gauge I0 = X - 137k, and the 548 x 2520 joint address.
Standard library only; no bytecode written. Prints PASS/FAIL lines and RESULT PASS|FAIL."""
from __future__ import annotations

import math
import sys

sys.dont_write_bytecode = True
OK = True


def line(label, cond, extra=""):
    global OK
    OK = OK and bool(cond)
    print(("PASS " if cond else "FAIL ") + label + (" " + extra if extra else ""))


# Operators as declared in SL-0017 (turn, mirror, corr, endure) on (n, s, k).
def turn(n, s, k, j): return (n + j, s, k + j)
def mirror(n, s, k): return (-n - (1 if s else 0), (137 - s) % 137, -k)
def corr(n, s, k): return (n - k, s, 0)
def endure(n, s, k, m): return (n + 4 * m, s, k)
def relocate(n, s, k, u): return (4 * (n // 4) + u // 137, u % 137, k)


X = lambda n, s: 137 * n + s
I0 = lambda n, s, k: X(n, s) - 137 * k

print("SL-0018 linearisation and coupling check\n")
print("[linearising coordinate and gauge, 200568 states incl. lifts of magnitude 10^20]")
bad = {"u": 0, "turn": 0, "mirror": 0, "corr": 0, "endure": 0, "relocate": 0}
count = 0
for n in list(range(-60, 60)) + [10**20, -(10**20) - 3]:
    for s in range(137):
        for k in list(range(-5, 6)) + [10**15]:
            count += 1
            x, i0, u = X(n, s), I0(n, s, k), X(n, s) % 548
            bad["u"] += u != 137 * (n % 4) + s
            for j in (-3, 1, 2, 7):
                t = turn(n, s, k, j)
                bad["turn"] += not (X(t[0], t[1]) == x + 137 * j and I0(*t) == i0)
            m = mirror(n, s, k)
            bad["mirror"] += not (X(m[0], m[1]) == -x and I0(*m) == -i0)
            c = corr(n, s, k)
            bad["corr"] += not (X(c[0], c[1]) == i0 and I0(*c) == i0 and c[2] == 0)
            for mm in (-2, 1, 5):
                e = endure(n, s, k, mm)
                bad["endure"] += not (X(e[0], e[1]) == x + 548 * mm and I0(*e) == i0 + 548 * mm)
            for u2 in (0, 137, 273, 547):
                r = relocate(n, s, k, u2)
                bad["relocate"] += not (I0(*r) - i0 == u2 - u and X(r[0], r[1]) % 548 == u2 and r[2] == k)
line("u = X mod 548 = 137(n mod 4) + s", bad["u"] == 0)
line("turn(j): X + 137j, I0 held", bad["turn"] == 0)
line("mirror: X to -X, I0 to -I0 (the carry-borrow is the negation)", bad["mirror"] == 0)
line("corr: X to I0, I0 held, k to 0 (I0 is the integer lift of the reference coordinate)", bad["corr"] == 0)
line("endure(m): X + 548m, u held, I0 + 548m", bad["endure"] == 0)
line("relocate(u'): I0 shifts by u' - u, c and k held", bad["relocate"] == 0, f"{count} states")

print("\n[ring facts]")
line("e1 = 137 and e2 = 412 are orthogonal idempotents mod 548", 137 * 137 % 548 == 137 and 412 * 412 % 548 == 412 and 137 * 412 % 548 == 0)
line("mirror fixes exactly u = 0 and u = 274 on Z/548", [u for u in range(548) if (-u) % 548 == u] == [0, 274])
line("137 = 1 mod 4, so X mod 4 = (q + s) mod 4 for the row tick", all((137 * q + s) % 4 == (q + s) % 4 for q in range(4) for s in range(137)))
line("CRT address A = s + 137((q - s) mod 4) has A mod 4 = q, not (q + s) mod 4", all(((s + 137 * ((q - s) % 4)) % 4 == q) for q in range(4) for s in range(137)))
line("the two Z/4 channels differ on 408 of 548 addresses", sum(1 for q in range(4) for s in range(137) if q != (q + s) % 4) == 408 and 4 * sum(1 for s in range(137) if s % 4) == 408, "(q + s) mod 4 = q exactly when s = 0 mod 4")

print("\n[coupling with the 2520-tick rail, exhaustive over 548 x 2520 pairs]")
line("gcd(548, 2520) = 4 and lcm = 345240", math.gcd(548, 2520) == 4 and math.lcm(548, 2520) == 345240)
inv_a, inv_b = pow(630, -1, 137), pow(137, -1, 630)
line("inverses used by the joint formula: 630^-1 = 132 mod 137, 137^-1 = 23 mod 630", (inv_a, inv_b) == (132, 23))
seen, wrong, rejected_ok = set(), 0, 0
for u in range(548):
    for m in range(2520):
        if u % 4 != m % 4:
            continue
        a, b, r = u // 4, m // 4, u % 4
        j = 4 * ((132 * 630 * a + 23 * 137 * b) % 86310) + r
        seen.add(j)
        wrong += not (j % 548 == u and j % 2520 == m)
line("joint address reproduces (u1, m2) for every phase-locked pair", wrong == 0, f"{len(seen)} addresses, 345240 expected")
line("phase-locked pairs are in bijection with Z/345240", len(seen) == 345240)
line("pairs with u1 != m2 mod 4 carry no address (548 x 2520 / 4 locked pairs only)", sum(1 for u in range(548) for m in range(2520) if u % 4 == m % 4) == 345240)

def period(step, mod):
    x, p = 0, 0
    while True:
        x, p = (x + step) % mod, p + 1
        if x == 0:
            return p
line("turn(1) steps +137 on the 2520 rail: period 2520", period(137, 2520) == 2520)
line("endure(1) steps +548 on the 2520 rail: period 630", period(548, 2520) == 630)
line("a 2520 lift steps +328 on the 548 ring: period 137", 2520 % 548 == 328 and period(2520, 548) == 137)
line("mirror fixes exactly X = 0 and X = 172620 on Z/345240, both with u1 = 0", [x for x in range(0, 345240) if (-x) % 345240 == x] == [0, 172620] and 172620 % 548 == 0 and 172620 % 2520 == 1260)
line("u = 274 is no longer fixed once the rail is attached (274 = 2 mod 4, fixed m2 are 0 and 1260)", 274 % 4 == 2 and [m for m in range(2520) if (-m) % 2520 == m] == [0, 1260])

print("\n[statements that hold for every input, so a run of them cannot fail]")
import random
from fractions import Fraction
rng = random.Random(20261127)
curl_ok = lock_ok = True
for _ in range(2000):
    pot = [X(rng.randrange(-10**9, 10**9), rng.randrange(137)) - 137 * rng.randrange(-10**6, 10**6) for _ in range(8)]
    d = {(i, j): pot[j] - pot[i] for i in range(8) for j in range(i + 1, 8)}
    curl_ok &= all(d[(i, j)] == d[(0, j)] - d[(0, i)] for i in range(1, 8) for j in range(i + 1, 8))
    x = pot[0]
    lock_ok &= (x % 548) % 4 == (x % 2520) % 4
line("pairwise differences of any 8 integer potentials have zero curl (21 cycle checks, 2000 arbitrary draws)", curl_ok)
line("X mod 548 and X mod 2520 agree mod 4 for any integer X (the phase lock is held by construction)", lock_ok)
viol = [(u, m) for u in range(548) for m in range(u % 4, 2520, 4) if (Fraction(360 * u, 548) - Fraction(360 * m, 2520)) % 90 != 0]
line("hue H = 360 u/548 and rail angle 360 m/2520 do NOT agree mod 90 degrees on locked pairs", len(viol) > 0, f"{len(viol)} of 345240 locked pairs disagree, e.g. {viol[0]}")

print("\nRESULT " + ("PASS" if OK else "FAIL"))
sys.exit(0 if OK else 1)
