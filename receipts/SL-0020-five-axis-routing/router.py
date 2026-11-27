"""SL-0020: five-axis CRT addressing over Z/345240 and a balanced paired-X router on the SL-0019 stored edge ledger."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

sys.dont_write_bytecode = True
_p = Path(__file__).resolve().parent.parent / "SL-0019-edge-ledger" / "ledger8.py"
_s = importlib.util.spec_from_file_location("ledger8", _p)
L = sys.modules.get("ledger8") or importlib.util.module_from_spec(_s)
sys.modules["ledger8"] = L
if not hasattr(L, "Carrier8"):
    _s.loader.exec_module(L)

MJ = 345240
AXES = {"o8": 8, "s": 137, "h9": 9, "h5": 5, "h7": 7}  # X mod 8, X mod 137 (= s), X mod 9, X mod 5, X mod 7


def coords(x):
    return tuple(x % m for m in AXES.values())


def idempotent(axis):
    """The unique E in Z/345240 with E = 1 mod the axis modulus and E = 0 mod every other axis modulus."""
    m = AXES[axis]
    rest = MJ // m
    return rest * pow(rest, -1, m) % MJ


class Router8(L.Carrier8):
    """Adds shift_X: X -> X + dX on one fiber with k held; declared delta on I0 is dX."""

    def _shift_live(self, i, dX):
        f = self.f[i]
        f.n, f.s = divmod(f.X + dX, 137)

    def shift_single(self, i, dX):  # one-sided: S moves by dX
        d = [0] * 8; d[i] = dX
        self._shift_live(i, dX); self._declare(d); self._record("shift_single", [i, dX])

    def route(self, i, j, axis, t):  # balanced: +t E on i, -t E on j; S held
        if i == j:
            raise ValueError("route needs two fibers")
        dX = t * idempotent(axis)
        d = [0] * 8; d[i] = dX; d[j] = -dX
        self._shift_live(i, dX); self._shift_live(j, -dX)
        self._declare(d); self._record("route", [i, j, axis, t])
