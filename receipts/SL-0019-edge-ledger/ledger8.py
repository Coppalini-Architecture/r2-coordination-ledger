"""SL-0019: eight (n, s, k) fibers with an independently stored edge table, a paired Moonlight lift,
and the separate colour calibration C2 v0. Standard library only.

Stored state: the 28 edge values E[(i, j)] = I0_j - I0_i and the sum S = sum of I0. Every operator updates E and S
from its own declared node deltas, never by reading I0 back from the fibers. The check compares stored against live."""
from __future__ import annotations

import hashlib
import json
import math
from fractions import Fraction

M548, M2520, MJ = 548, 2520, 345240
PAIRS = [(i, j) for i in range(8) for j in range(i + 1, 8)]


class Fiber:
    """(n, s, k) with the SL-0017 operators; X = 137n + s, I0 = X - 137k."""

    def __init__(self, n=0, s=0, k=0):
        if not 0 <= s < 137:
            raise ValueError("s out of range")
        self.n, self.s, self.k = int(n), int(s), int(k)

    X = property(lambda f: 137 * f.n + f.s)
    I0 = property(lambda f: f.X - 137 * f.k)
    u = property(lambda f: f.X % M548)
    m2 = property(lambda f: f.X % M2520)

    def turn(self, j): self.n, self.k = self.n + j, self.k + j
    def mirror(self): self.n, self.s, self.k = -self.n - (1 if self.s else 0), (137 - self.s) % 137, -self.k
    def corr(self): self.n, self.k = self.n - self.k, 0
    def endure(self, m): self.n += 4 * m
    def relocate(self, u): self.n, self.s = 4 * (self.n // 4) + u // 137, u % 137

    def mlift(self, p):  # X -> X + 2520 p, k held
        self.n, self.s = divmod(self.X + M2520 * p, 137)

    def shift_I0(self, delta):  # endure carry, then relocate; returns the lift carry
        carry, u = divmod(self.u + delta, M548)
        if carry:
            self.endure(carry)
        self.relocate(u)
        return carry

    def head(self): return f"{self.n},{self.s:03d},{self.k}"


class Carrier8:
    def __init__(self, ticks, mut=None):
        self.f = [Fiber() for _ in range(8)]
        for i, u in enumerate(ticks):
            self.f[i].relocate(u)
        self.mut = mut  # a named wrong declaration, used only by the mutation check
        iv = [x.I0 for x in self.f]
        self.E = {(i, j): iv[j] - iv[i] for i, j in PAIRS}  # stored once at the start, then only declared updates
        self.S = sum(iv)
        self.h = hashlib.sha256(b"SL-0019-EDGE-LEDGER-GENESIS").hexdigest()
        self.log = []
        self.carries = set()

    # declared updates -------------------------------------------------------
    def _declare(self, d):
        for i, j in PAIRS:
            self.E[(i, j)] += d[j] - d[i]
        self.S += sum(d)

    def _record(self, op, args):
        payload = json.dumps({"step": len(self.log), "op": op, "args": args, "edges": [self.E[p] for p in PAIRS],
                              "S": self.S, "heads": [x.head() for x in self.f], "prev": self.h}, sort_keys=True).encode()
        self.h = hashlib.sha256(payload).hexdigest()
        self.log.append((op, self.h))

    # operators --------------------------------------------------------------
    def turn(self, i, j): self.f[i].turn(j); self._record("turn", [i, j])          # I0 held: no declared change
    def corr(self, i): self.f[i].corr(); self._record("corr", [i])                  # I0 held: no declared change

    def mirror_all(self):
        for x in self.f:
            x.mirror()
        if self.mut != "mirror-keeps-edges":
            for p in PAIRS:
                self.E[p] = -self.E[p]
        self.S = -self.S
        self._record("mirror_all", [])

    def endure(self, i, m):
        d = [0] * 8; d[i] = (-548 if self.mut == "endure-sign" else 548) * m
        self.f[i].endure(m); self._declare(d); self._record("endure", [i, m])

    def relocate(self, i, u):
        d = [0] * 8; d[i] = u - self.f[i].u
        self.f[i].relocate(u); self._declare(d); self._record("relocate", [i, u])

    def directed(self, src, dst, u):
        delta = u - self.f[src].u
        d = [0] * 8; d[src] = delta; d[dst] = -delta
        self.f[src].relocate(u)
        self.carries.add(self.f[dst].shift_I0(-delta))
        self._declare(d); self._record("directed", [src, dst, u])

    def broadcast(self, src, u):
        delta = u - self.f[src].u
        q, rem = divmod(-delta, 7)
        partners = [m for m in range(8) if m != src]
        d = [0] * 8; d[src] = delta
        self.f[src].relocate(u)
        for idx, m in enumerate(partners):
            share = q + (1 if idx < rem else 0)
            if self.mut == "broadcast-share" and idx == 0:
                share += 1
            d[m] = q + (1 if idx < rem else 0)
            self.carries.add(self.f[m].shift_I0(share))
        self._declare(d); self._record("broadcast", [src, u])

    def lift_single(self, i, p):  # moves S by 2520 p
        d = [0] * 8; d[i] = M2520 * p
        self.f[i].mlift(p); self._declare(d); self._record("lift_single", [i, p])

    def lift_pair(self, i, j, p):  # (i, +p) and (j, -p): S held
        if i == j:
            raise ValueError("pair lift needs two fibers")
        d = [0] * 8; d[i] = M2520 * p; d[j] = -M2520 * p
        if self.mut == "pair-as-single":
            d[j] = 0
        self.f[i].mlift(p); self.f[j].mlift(-p); self._declare(d); self._record("lift_pair", [i, j, p])

    # checks -----------------------------------------------------------------
    def live_I0(self): return [x.I0 for x in self.f]
    def edges_match(self): return all(self.E[(i, j)] == self.f[j].I0 - self.f[i].I0 for i, j in PAIRS)
    def sum_matches(self): return self.S == sum(self.live_I0())

    def stored_curl_zero(self):
        t = lambda a, b: self.E[(a, b)]
        return all(t(i, j) + t(j, k) == t(i, k) for i in range(8) for j in range(i + 1, 8) for k in range(j + 1, 8))

    def reconstruct(self):  # every I0 from the stored sum and the 7 root edges alone
        tot = self.S - sum(self.E[(0, j)] for j in range(1, 8))
        if tot % 8:
            return None
        i0 = tot // 8
        return [i0] + [i0 + self.E[(0, j)] for j in range(1, 8)]


# Colour calibration C2 v0: a declared reader over the joint address. It is separate from palette 1 and makes no
# claim that the iris angle and the rail angle agree; r4 = u mod 4 = (q + s) mod 4 is the only shared quantity.
def c2_encode(n, s, k):
    f = Fiber(n, s, k)
    h, t = Fraction(f.u, M548), Fraction(f.m2, M2520)
    return f"C2v0|r4={f.u % 4}|H={h.numerator}/{h.denominator}|T={t.numerator}/{t.denominator}|J={f.X % MJ}"


def c2_decode(text):
    parts = text.split("|")
    if len(parts) != 5 or parts[0] != "C2v0":
        raise ValueError("header")
    kv = dict(p.split("=", 1) for p in parts[1:] if "=" in p)
    if list(kv) != ["r4", "H", "T", "J"]:
        raise ValueError("fields")
    ticks = []
    for key, mod in (("H", M548), ("T", M2520)):
        num, _, den = kv[key].partition("/")
        if not (num.isdigit() and den.isdigit()) or (num != "0" and num.startswith("0")) or den.startswith("0"):
            raise ValueError("fraction form")
        a, b = int(num), int(den)
        if b == 0 or math.gcd(a, b) != 1 or a >= b:
            raise ValueError("fraction not reduced or out of range")
        v = Fraction(a, b) * mod
        if v.denominator != 1:
            raise ValueError("not a tick")
        ticks.append(int(v))
    u, m = ticks
    if u % 4 != m % 4 or kv["r4"] != str(u % 4):
        raise ValueError("phase lock")
    if not kv["J"].isdigit() or (kv["J"] != "0" and kv["J"].startswith("0")):
        raise ValueError("address form")
    j = int(kv["J"])
    if j >= MJ or j % M548 != u or j % M2520 != m:
        raise ValueError("joint address")
    return j
