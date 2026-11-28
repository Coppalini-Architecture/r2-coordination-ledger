"""SL-0027 check: scope return, the phase readers phi / u / A, lifted phase k, retained-reference classes, and the transport metric.
Standard library only; no bytecode written. Prints PASS/FAIL lines and RESULT PASS|FAIL.
Namespace: H_pi := C1^2 (the half-turn). Pi is the mirror of the IUI material and is not used as a half-turn here."""
from __future__ import annotations

import heapq
import sys
from collections import deque
from fractions import Fraction as F

sys.dont_write_bytecode = True
OK = True


def line(label, cond, extra=""):
    global OK
    OK = OK and bool(cond)
    print(("PASS " if cond else "FAIL ") + label + (" " + extra if extra else ""))


# State (n, s, k); n = 4c + q; reference (n - k, s, 0). Operators as declared in SL-0017.
turn = lambda S, j: (S[0] + j, S[1], S[2] + j)
C1 = lambda S: turn(S, 1)
C1i = lambda S: turn(S, -1)
Hpi = lambda S: turn(S, 2)
corr = lambda S: (S[0] - S[2], S[1], 0)
endure = lambda S, m=1: (S[0] + 4 * m, S[1], S[2])
mirror = lambda S: (-S[0] - (1 if S[1] else 0), (137 - S[1]) % 137, -S[2])
X = lambda S: 137 * S[0] + S[1]
I0 = lambda S: X(S) - 137 * S[2]
q_of = lambda S: S[0] % 4
c_of = lambda S: S[0] // 4
phi = lambda q, s: F(q, 4) + F(s, 137)          # in turns: phi = 2 pi (q/4 + s/137)
phiS = lambda S: phi(q_of(S), S[1]) % 1
u_of = lambda q, s: 137 * q + s
A_of = lambda q, s: (s + 137 * ((q - s) % 4)) % 548
B_of = lambda q, s: (137 * q + 4 * s) % 548      # phi = 2 pi B / 548

print("SL-0027 scope return, phase readers, lifted phase, reference classes and transport metric\n")

# 1. Scope return -------------------------------------------------------------------------------------------------------
print("[1. scope-return continuation: visible return is not state return]")
big = [(n, s, k) for n in (-9, 0, 5, 10**20 + 3) for s in (0, 1, 98, 136) for k in (-3, 0, 1, 10**15)]
line("continuous form: U_pi z = -z differs from z for every z != 0, and the line [z] (the scope read, the function z -> z^2) returns: (-z)^2 = z^2",
     all(F(-a) ** 2 == F(a) ** 2 and -a != a for a in (F(1, 3), F(-7), F(10 ** 20))))
line("finite form: H_pi = C1^2 never fixes a state, and the scope read sc(S) = (q mod 2, s) (equivalently 2 phi mod 1) is unchanged by H_pi on all sampled states",
     all(Hpi(S) != S and (q_of(Hpi(S)) % 2, Hpi(S)[1]) == (q_of(S) % 2, S[1]) and (2 * phiS(Hpi(S))) % 1 == (2 * phiS(S)) % 1 for S in big))
line("H_pi shifts phi by one half turn exactly: phi(H_pi S) = phi(S) + 1/2 on all 548 (q,s)",
     all((phi((q + 2) % 4, s) - phi(q, s)) % 1 == F(1, 2) for q in range(4) for s in range(137)))
line("four quarter-turns return every (q,s)-reader: C1^4 S has the same q, s, u, A and phi, and C1^(4m) for m in -3..3 and 10^20 lifts",
     all((q_of(turn(S, 4 * m)), turn(S, 4 * m)[1]) == (q_of(S), S[1]) for S in big for m in range(-3, 4)))
line("no function of (q, s) detects the return: C1^(4m) S != S for m != 0 while (q, s) is equal; X moves by 548 m and the lift c by m",
     all(turn(S, 4 * m) != S and X(turn(S, 4 * m)) - X(S) == 548 * m and c_of(turn(S, 4 * m)) - c_of(S) == m for S in big for m in (-3, -1, 1, 2)))
line("the lift-aware J = X mod 345240 returns only at m = 630 endures: the least m > 0 with 548 m = 0 mod 345240 is 630, and the super-lift X div 345240 advances by 1 there",
     min(m for m in range(1, 1000) if (548 * m) % 345240 == 0) == 630
     and all((X(turn(S, 4 * 630)) // 345240) - (X(S) // 345240) == 1 and X(turn(S, 4 * 630)) % 345240 == X(S) % 345240 for S in big if X(S) >= 0))
line("a retained receipt or lift is therefore necessary: the pair (reader value, c) separates all C1^(4m) S for m in -50..50 on every sampled S",
     all(len({(phiS(turn(S, 4 * m)), c_of(turn(S, 4 * m))) for m in range(-50, 51)}) == 101 for S in big))

# 2. Reader non-identification ------------------------------------------------------------------------------------------
print("\n[2. the phase readers phi, u and A are three different 548-addresses]")
pairs = [(q, s) for q in range(4) for s in range(137)]
line("phi is injective on all 548 (q,s): phi = 2 pi B/548 with B = 137 q + 4 s mod 548 takes 548 distinct values",
     len({B_of(q, s) for q, s in pairs}) == 548 and all(F(B_of(q, s), 548) == phi(q, s) % 1 for q, s in pairs))
line("u = 137 q + s and the CRT address A (A mod 4 = q, A mod 137 = s) are bijections of the 548 (q,s)",
     len({u_of(q, s) for q, s in pairs}) == 548 and len({A_of(q, s) for q, s in pairs}) == 548
     and all(A_of(q, s) % 4 == q and A_of(q, s) % 137 == s for q, s in pairs))
eq_pu = [(q, s) for q, s in pairs if B_of(q, s) == u_of(q, s)]
eq_pA = [(q, s) for q, s in pairs if B_of(q, s) == A_of(q, s)]
eq_uA = [(q, s) for q, s in pairs if u_of(q, s) == A_of(q, s)]
line("phi agrees with u on exactly 4 of 548 states, the states (q, 0)", eq_pu == [(q, 0) for q in range(4)], f"{eq_pu}")
line("phi agrees with A on exactly 4 of 548 states, the same states (q, 0)", eq_pA == [(q, 0) for q in range(4)], f"{eq_pA}")
line("u agrees with A on exactly 140 of 548 states (s = 0 mod 4) and differs on 408", len(eq_uA) == 140 and len(pairs) - len(eq_uA) == 408
     and all(s % 4 == 0 for q, s in eq_uA))
line("the three readers agree exactly on the zero sector s = 0 and nowhere else: B - u = 3 s mod 548, and 3 s = 0 mod 548 only at s = 0 for s in 0..136",
     all((B_of(q, s) - u_of(q, s)) % 548 == (3 * s) % 548 for q, s in pairs) and [s for s in range(137) if (3 * s) % 548 == 0] == [0])
line("phi is the CRT address with the 137-coordinate rescaled by the automorphism s -> 4 s of Z137: B(q, s) = A(q, 4 s mod 137) on all 548",
     all(B_of(q, s) == A_of(q, (4 * s) % 137) for q, s in pairs))
line("C1 is a quarter turn of phi (+137 positions of 548) for every state, and a quarter turn of u (+137); an s-step is +4 positions of phi and +1 of u",
     all((B_of((q + 1) % 4, s) - B_of(q, s)) % 548 == 137 for q, s in pairs) and (B_of(0, 1) - B_of(0, 0)) % 548 == 4 and u_of(0, 1) - u_of(0, 0) == 1)
line("the projection phi hides only the lift: states with equal phi have equal (q, s), and differ at most in c and k",
     all(len({(q, s) for q, s in pairs if B_of(q, s) == b}) == 1 for b in range(548)))

# 3. Lifted phase ---------------------------------------------------------------------------------------------------------
print("\n[3. k is the lifted phase displacement]")
rng_states = [(n, s, k) for n in list(range(-40, 41)) + [10**20 + 1, -(10**20) - 7] for s in (0, 5, 136) for k in list(range(-13, 14)) + [10**15 + 3]]
def ref(S): return corr(S)
line("k = 4 (c - c_ref) + (q - q_ref) exactly, with (q, c) of the state and (q_ref, c_ref) of its reference Corr S, over all sampled states including 10^20 lifts",
     all(S[2] == 4 * (c_of(S) - c_of(ref(S))) + (q_of(S) - q_of(ref(S))) for S in rng_states))
line("Delta phi = phi(S) - phi(Corr S) = (q - q_ref)/4 = (k mod 4)/4 turns, i.e. (pi/2)(k mod 4), on all sampled states",
     all((phiS(S) - phiS(ref(S))) % 1 == F(S[2] % 4, 4) for S in rng_states))
line("the same k is the SL-0018 gauge: X - I0 = 137 k, and turn holds I0 while moving k",
     all(X(S) - I0(S) == 137 * S[2] and I0(turn(S, 3)) == I0(S) for S in rng_states))
line("the reference phase is not moved by C1: (q_ref, s) = (phi-address of Corr S) is held by C1, C1^-1, H_pi and Corr, and moved by E only in c_ref",
     all(corr(f(S))[1] == S[1] and corr(f(S))[0] % 4 == corr(S)[0] % 4 for S in rng_states for f in (C1, C1i, Hpi, corr))
     and all(corr(endure(S))[0] - corr(S)[0] == 4 for S in rng_states))

# 4. Reference classes ------------------------------------------------------------------------------------------------------
print("\n[4. retained-reference reachability: T = {C1, C1^-1, H_pi, Corr, E, E^-1}]")
OPS = {"C1": C1, "C1i": C1i, "Hpi": Hpi, "Corr": corr, "E": endure, "Ei": lambda S: endure(S, -1)}
W_N, W_K = 72, 36
def reach(src, ops=OPS, wn=W_N, wk=W_K):
    d = {src: 0}
    dq = deque([src])
    while dq:
        x = dq.popleft()
        for f in ops.values():
            y = f(x)
            if abs(y[0]) <= wn and abs(y[2]) <= wk and y not in d:
                d[y] = d[x] + 1
                dq.append(y)
    return d
cls = lambda S: (S[1], (S[0] - S[2]) % 4)
ok_inv, ok_all = True, True
for src in ((5, 3, 2), (0, 0, 0), (-7, 136, 5), (30, 50, -11)):
    R = reach(src)
    ok_inv &= all(cls(S) == cls(src) for S in R)
    core = [(n, src[1], k) for n in range(-30, 31) for k in range(-10, 11) if (n - k) % 4 == (src[0] - src[2]) % 4]
    ok_all &= all(S in R for S in core)
line("s and r = (n - k) mod 4 are invariant under every operator of T (BFS from four sources, window |n| <= 72, |k| <= 36)", ok_inv)
line("every state of the same class in the core |n| <= 30, |k| <= 10 is reached", ok_all)
def word(Sa, Sb):
    """Explicit word from Sa to Sb in the same class: j = k_b - k_a C1 steps, then m = (I0_b - I0_a)/548 endures."""
    j = Sb[2] - Sa[2]
    m = ((Sb[0] - Sb[2]) - (Sa[0] - Sa[2])) // 4
    S = Sa
    S = turn(S, j) if j else S
    return endure(S, m)
rnd = [(n, s, k) for n in (-9, 4, 10**20 + 5) for s in (0, 17, 136) for k in (-12, 0, 7, 10**15)]
line("constructive proof: for any two states of one class the word C1^j E^m with j = k_b - k_a, m = (I0_b - I0_a)/548 reaches the target (including 10^20 lifts)",
     all(word(a, b2) == b2 for a in rnd for b in rnd
             for b2 in [(b[0] - ((b[0] - b[2]) - (a[0] - a[2])) % 4, a[1], b[2])]))
line("the classes are the 548 reference addresses (s, q_ref): exactly 137 x 4 = 548, and the class of S is the phase address of Corr S",
     len({cls((n, s, k)) for n in range(8) for s in range(137) for k in range(4)}) == 548 and all(cls(S) == (corr(S)[1], corr(S)[0] % 4) for S in rng_states))
miss = [S for S in reach((5, 3, 2)) if cls(S) != cls((5, 3, 2))]
line("a state of another class is never reached: 0 reached states leave the class", len(miss) == 0)

print("   [with the mirror adjoined; Pi is the mirror]")
involution = lambda s, r: ((137 - s) % 137, (-r - (1 if s else 0)) % 4)
line("the mirror is an involution on states and sends the class (s, r) to (-s mod 137, -r - [s != 0] mod 4)",
     all(mirror(mirror(S)) == S for S in rng_states) and all(cls(mirror(S)) == involution(*cls(S)) for S in rng_states))
orbits = {frozenset({(s, r), involution(s, r)}) for s in range(137) for r in range(4)}
fixed = [(s, r) for s in range(137) for r in range(4) if involution(s, r) == (s, r)]
line("adjoining the mirror merges the 548 classes into 275 orbits: 2 fixed classes (s = 0, r = 0 and r = 2) and 273 pairs", len(orbits) == 275 and fixed == [(0, 0), (0, 2)])
OPS_M = dict(OPS, Pi=mirror)
okm = True
for src in ((5, 3, 2), (0, 0, 1), (-7, 136, 5)):
    R = reach(src, OPS_M, 40, 20)
    orb = {cls(src), involution(*cls(src))}
    okm &= all(cls(S) in orb for S in R)
    okm &= all(S in R for n in range(-12, 13) for k in range(-6, 7) for s in {src[1], (137 - src[1]) % 137}
               for S in [(n, s, k)] if cls(S) in orb)
line("with the mirror in T, the reachable states are exactly those whose class lies in the orbit of the source class (three sources)", okm)
line("the mirror acts on the phase reader as phi -> -phi - 1/4 turn for s != 0 and phi -> -phi for s = 0",
     all(phiS(mirror(S)) == ((-phiS(S) - F(1, 4)) % 1 if S[1] else (-phiS(S)) % 1) for S in rng_states))
line("namespace lock: the half-turn is H_pi = C1^2 with iota(S, H_pi) = phi(H_pi S) - phi(S) = 1/2 turn on every state; the mirror gives iota = -2 phi - 1/4 (s != 0), which depends on the state",
     all((phiS(Hpi(S)) - phiS(S)) % 1 == F(1, 2) for S in rng_states)
     and len({(phiS(mirror(S)) - phiS(S)) % 1 for S in rng_states}) > 3)

# 5. Directed metric ------------------------------------------------------------------------------------------------------
print("\n[5. the metric generated by motion; Corr makes it directed]")
def dijkstra(src, w, wn=W_N, wk=W_K):
    dist = {src: 0}
    heap = [(0, src)]
    while heap:
        d, x = heapq.heappop(heap)
        if d > dist.get(x, 1e18):
            continue
        for name, f in OPS.items():
            y = f(x)
            if abs(y[0]) > wn or abs(y[2]) > wk:
                continue
            nd = d + w(name, x)
            if nd < dist.get(y, 1e18):
                dist[y] = nd
                heapq.heappush(heap, (nd, y))
    return dist
unit = lambda name, S: 1
res = []
for k in (-9, -6, -1, 1, 2, 3, 6, 9, 20):
    a = (12, 40, k)
    d_fwd = dijkstra(a, unit)[corr(a)]
    d_back = dijkstra(corr(a), unit)[a]
    res.append((k, d_fwd, d_back))
line("unit costs: d(S, Corr S) = 1 and d(Corr S, S) = ceil(k/2) for k > 0, = |k| for k < 0 (H_pi = +2 only, no H_pi inverse in T)",
     all(f == 1 and b == ((k + 1) // 2 if k > 0 else -k) for k, f, b in res), f"(k, forward, back) = {res}")
line("the unit-cost distance is therefore not symmetric and not |k|: it is a directed transport metric", any(f != b for k, f, b in res) and all(f == 1 for k, f, b in res))
line("positivity: in the unit-cost run from a core state, distance 0 occurs only at the source", all(sum(1 for v in dijkstra(a, unit).values() if v == 0) == 1 for a in [(12, 40, 3), (-8, 5, -2)]))
import random
random.seed(27)
core = [(n, 7, k) for n in range(-20, 21) for k in range(-6, 7) if (n - k) % 4 == 1]
D0 = {a: dijkstra(a, unit) for a in random.sample(core, 12)}
tri = True
keys = list(D0)
for a in keys:
    for b in keys:
        for c in keys:
            if b in D0[a] and c in D0[b] and c in D0[a]:
                tri &= D0[a][c] <= D0[a][b] + D0[b][c]
line("shortest-path distance satisfies the triangle inequality on all ordered triples among 12 core states (1728 triples)", tri and len(keys) == 12)

# 6. Corr cost law --------------------------------------------------------------------------------------------------------
print("\n[6. declared cost laws for Corr]")
W1, WE = 3, 5                                    # declared integer unit costs for C1 and E
lawA = lambda name, S: {"C1": W1, "C1i": W1, "Hpi": 2 * W1, "Corr": 7, "E": WE, "Ei": WE}[name]
lawB = lambda name, S: {"C1": W1, "C1i": W1, "Hpi": 2 * W1, "Corr": W1 * abs(S[2]), "E": WE, "Ei": WE}[name]
line("law A (w(Corr) a constant, here 7): d(S, Corr S) = min(7, 3|k|) is independent of the size of k for |k| >= 3, while the return costs 3 ceil(k/2) or 3|k|",
     all(dijkstra((12, 40, k), lawA)[corr((12, 40, k))] == min(7, W1 * abs(k)) for k in (-9, -4, -2, 1, 3, 8, 20)))
a = [(n, 11, k) for n in range(-14, 15) for k in range(-6, 7) if (n - k) % 4 == 0]
bad = 0
for src in random.sample(a, 10):
    Dm = dijkstra(src, lawB)
    for tgt in a:
        if abs(tgt[0]) <= 18 and abs(tgt[2]) <= 6 and tgt in Dm:
            closed = W1 * abs(tgt[2] - src[2]) + WE * abs(I0(tgt) - I0(src)) // 548
            bad += Dm[tgt] != closed
line("law B (w(Corr; S) = w(C1) |k|, w(H_pi) = 2 w(C1), declared): Dijkstra equals the closed form d = w(C1) |Delta k| + w(E) |Delta I0| / 548 on every sampled pair, and 0 mismatches",
     bad == 0)
line("law B is symmetric: d(S, T) = d(T, S) for all sampled ordered pairs, and Corr is no shortcut: d(S, Corr S) = d(Corr S, S) = w(C1) |k|",
     all(dijkstra((12, 40, k), lawB)[corr((12, 40, k))] == W1 * abs(k) == dijkstra(corr((12, 40, k)), lawB)[(12, 40, k)] for k in (-9, -2, 1, 6, 20))
     and all(W1 * abs(t[2] - s_[2]) + WE * abs(I0(t) - I0(s_)) // 548 == W1 * abs(s_[2] - t[2]) + WE * abs(I0(s_) - I0(t)) // 548 for s_ in a[:5] for t in a[:5]))
line("law B is a metric on each class: d = 0 only at equality (a state is fixed by (k, I0) within its s-fibre), and the cost law is a declaration, not a derivation",
     all((W1 * abs(t[2] - s_[2]) + WE * abs(I0(t) - I0(s_)) // 548 == 0) == (s_ == t) for s_ in a[:8] for t in a[:8]))

print("\nRESULT " + ("PASS" if OK else "FAIL"))
sys.exit(0 if OK else 1)
