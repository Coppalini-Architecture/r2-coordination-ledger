"""TURN-REPRESENTATION-001: the matrix turn C1 acting on the 548 phase addresses.

Matrix side (exact integers): C1 = [[0,-1],[1,0]], Pi = diag(1,-1). Finite side: tau(u) = u + 137 mod 548, mu(u) = -u mod 548.
Declared action rho on generators: rho(C1) = tau, rho(Pi) = mu; extended to words by composition. A word is read left to right as a sequence of actions: in "ab", a acts first, then b (u -> B(A u), matrix M = B A).
Standard library only."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

sys.dont_write_bytecode = True

N = 548
STEP = 137
C1 = ((0, -1), (1, 0))
PI = ((1, 0), (0, -1))
I2 = ((1, 0), (0, 1))


def mmul(a, b):
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(2)) for j in range(2)) for i in range(2))


def mvec(m, v):
    return (m[0][0] * v[0] + m[0][1] * v[1], m[1][0] * v[0] + m[1][1] * v[1])


def tau(u: int) -> int:
    return (u + STEP) % N


def mu(u: int) -> int:
    return (-u) % N


GEN_MAT = {"c": C1, "p": PI}
GEN_PERM = {"c": tau, "p": mu}


def word_matrix(word: str):
    m = I2
    for ch in word:           # word "ab": a acts first, then b; after the loop m = B A
        m = mmul(GEN_MAT[ch], m)
    return m


def word_perm(word: str):
    """Permutation of 0..547 as a tuple; same action order as word_matrix (first letter acts first)."""
    perm = tuple(range(N))
    for ch in word:
        f = GEN_PERM[ch]
        perm = tuple(f(x) for x in perm)
    return perm


def c1_power(k: int):
    m = I2
    for _ in range(k % 4):
        m = mmul(C1, m)
    return m


def rho_c1_power(k: int):
    """rho(C1^k) as a permutation: u -> u + 137 k mod 548 (k any integer)."""
    return tuple((u + STEP * k) % N for u in range(N))


def load_carrier():
    path = Path(__file__).resolve().parent.parent / "SL-0010-phase-carrier-001" / "carrier.py"
    spec = importlib.util.spec_from_file_location("sl0010_carrier", path)
    mod = sys.modules.get("sl0010_carrier") or importlib.util.module_from_spec(spec)
    sys.modules["sl0010_carrier"] = mod
    if not hasattr(mod, "State"):
        spec.loader.exec_module(mod)
    return mod


def load_adapter():
    path = Path(__file__).resolve().parent.parent / "SL-0012-crt-adapter" / "adapter.py"
    spec = importlib.util.spec_from_file_location("sl0012_adapter", path)
    mod = sys.modules.get("sl0012_adapter") or importlib.util.module_from_spec(spec)
    sys.modules["sl0012_adapter"] = mod
    if not hasattr(mod, "crt_from_row"):
        spec.loader.exec_module(mod)
    return mod
