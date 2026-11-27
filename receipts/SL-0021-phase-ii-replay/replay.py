"""SL-0021 replay: runs the supplied Phase II router source unchanged, compares it with the printed report, replays its
operator log on the SL-0019/SL-0020 stored edge ledger, tests the report's stated claims, and corrects SL-0020.
Standard library only; no bytecode written. The supplied source is arithmetic, hashlib, json and random only."""
from __future__ import annotations

import contextlib
import hashlib
import importlib.util
import io
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
_sp = importlib.util.spec_from_file_location("router", HERE.parent / "SL-0020-five-axis-routing" / "router.py")
R = importlib.util.module_from_spec(_sp); sys.modules["router"] = R; _sp.loader.exec_module(R)
OK = True


def line(label, cond, extra=""):
    global OK
    OK = OK and bool(cond)
    print(("PASS " if cond else "FAIL ") + label + (" " + extra if extra else ""))


SRC = (HERE / "phase2_router.py").read_text(encoding="utf-8")
# the only change made to run it: record each committed operator and its meta
inst = SRC.replace("    def _commit(self, op: str, meta: dict):\n", "    def _commit(self, op: str, meta: dict):\n        LOG.append((op, meta))\n", 1)
assert inst != SRC
ns = {"LOG": [], "__name__": "phase2"}
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    exec(compile(inst, "phase2_router.py", "exec"), ns)
printed = buf.getvalue()
LOG = ns["LOG"]; router = ns["router"]

print("SL-0021 Phase II replay\n")
print("[the supplied source, unchanged, against the printed report]")
line("source SHA-256 retained", hashlib.sha256(SRC.encode()).hexdigest() == "27cf902f54f7f1c89fd605e15cb07ea361db77e35672fcd2f65d94e4e523a4c8", "27cf902f54f7f1c8...")
line("report: 502 committed steps", len(router.trace) == 502 and len(LOG) == 502)
mirrors = sum(1 for op, _ in LOG if op == "global_mirror")
line("report: 45 global mirrors", mirrors == 45)
line("report: sum of I0 1370908 at the start and -1370908 at the end", "INIT_SUM: 1370908 FINAL_SUM: -1370908" in printed)
line("report: final chain hash 912dbc69...bcc0a", router._hash == "912dbc69aa2528145afa930b15e5f2c94910796d6665c928f1f500b8ce6bcc0a")
heads = ["-328354,127,0", "-138835,011,0", "74337,028,0", "68786,053,0", "-24220,112,0", "-31395,030,0", "119126,130,0", "250544,108,0"]
joint = [242069, 313056, 172237, 102255, 134372, 187035, 94112, 145876]
slift = [-131, -56, 29, 27, -10, -13, 47, 99]
snaps = [f.snapshot() for f in router.fibers]
line("report: the eight final heads", [s["head"] for s in snaps] == heads)
line("report: the eight joint addresses and super-lifts", [s["J"] for s in snaps] == joint and [s["slift"] for s in snaps] == slift)
line("the run holds k = 0 on every fiber at every step (it exercises X-routing and mirror, not turn or corr)", all(f.k == 0 for f in router.fibers) and all(s["head"].endswith(",0") for s in snaps))
kinds = {}
for op, _ in LOG: kinds[op] = kinds.get(op, 0) + 1
line("operator mix of the 502 steps", set(kinds) == {"route_axis_pair", "route_parallel_bundle", "global_mirror"}, str(sorted(kinds.items())))

print("\n[its operator log replayed on the stored edge ledger of SL-0019 and SL-0020]")
c = R.Router8([0] * 8)
for i, tup in enumerate(ns["init_tuples"]):
    X = ns["encode_5d"](*tup)
    c.f[i].n, c.f[i].s = divmod(X, 137)
c.E = {(i, j): c.f[j].I0 - c.f[i].I0 for i, j in R.L.PAIRS}; c.S = sum(c.live_I0())
S0, mir = c.S, 0
good = dict(edges=True, sum=True, curl=True, recon=True, dc=True)
for op, meta in LOG:
    if op == "global_mirror":
        c.mirror_all(); mir += 1
    else:
        src, dst, dX = meta["src"], meta["dst"], meta["delta_X"]
        c0s, c0d = c.f[src].n // 4, c.f[dst].n // 4
        c.shift_single(src, dX); c.shift_single(dst, -dX)
        good["dc"] &= (c.f[src].n // 4 - c0s == meta["dc_src"]) and (c.f[dst].n // 4 - c0d == meta["dc_dst"])
    good["edges"] &= c.edges_match(); good["sum"] &= c.sum_matches() and c.S == (S0 if mir % 2 == 0 else -S0)
    good["curl"] &= c.stored_curl_zero(); good["recon"] &= c.reconstruct() == c.live_I0()
line("stored edges equal live edges after all 502 steps", good["edges"])
line("sum of I0 is (-1)^mirrors times its start after every step", good["sum"])
line("stored table has zero curl, and all eight I0 rebuild from sum and root edges, every step", good["curl"] and good["recon"])
line("lift change dc_src and dc_dst in the report equals the lift change on the independent fibers at every routed step", good["dc"])
line("final heads of the independent replay equal the report's", [f.head() for f in c.f] == heads)

print("\n[claims in the report, tested]")
E = R.idempotent
line("idempotents in the report equal the SL-0020 idempotents", (ns["E_O8"], ns["E_S"], ns["E_H9"], ns["E_H5"], ns["E_H7"]) == (E("o8"), E("s"), E("h9"), E("h5"), E("h7")))
line("report: E_h9, E_h5, E_h7 move only the lift (548 x 350, 252, 270)", [E(a) // 548 for a in ("h9", "h5", "h7")] == [350, 252, 270] and all(E(a) % 548 == 0 for a in ("h9", "h5", "h7")))
line("report: E_o8 moves u by +137 with lift 236 or 237; E_s moves u by +412 with lift 151 or 152",
     E("o8") % 548 == 137 and E("s") % 548 == 412 and {(x + E("o8")) // 548 - x // 548 for x in range(548)} == {236, 237} and {(x + E("s")) // 548 - x // 548 for x in range(548)} == {151, 152})
line("report's step +280 moves only the mod 9 coordinate (0 mod 8, 5, 7; 1 mod 9)", (280 % 8, 280 % 5, 280 % 7, 280 % 9) == (0, 0, 0, 1))
line("report: endure(1) steps +4 mod 8, -1 mod 9, +3 mod 5, +2 mod 7", (548 % 8, 548 % 9, 548 % 5, 548 % 7) == (4, 8, 3, 2))
line("report: impulses d in [-547, 547] give 1095 distinct (u, m2, carry) from every one of 548 starts",
     all(len({((x + d) % 548, (x + d) % 2520, (x + d) // 548 - x // 548) for d in range(-547, 548)}) == 1095 for x in range(548)))
line("report: 'mirror swaps r0 with r3 and r1 with r2' does NOT hold; mirror sends r4 to -r4, so r0 and r2 hold and r1, r3 swap", [(-r) % 4 for r in range(4)] == [0, 3, 2, 1])
drift = ns["FiveAxisHarmonicRouter"]()
before_ok = drift.verify_zero_curl(); drift.fibers[3].shift_X(73)
line("report: 'an unbalanced single-node drift violates the 21 zero-curl checks' does NOT hold for the supplied check, which rebuilds edges from live I0: after a one-node drift of +73 it still returns True while the sum of I0 is 73", before_ok and drift.verify_zero_curl() and drift.global_I0_sum == 73)

print("\n[correction of SL-0020: the shift of E_s on the 548 ring]")
line("E_s mod 548 is 412 = -136, not -137; E_o8 mod 548 is 137 = +137", E("s") % 548 == 412 and (E("s") % 548) - 548 == -136 and E("o8") % 548 == 137)
line("412 = 3 x 137 + 1, with r4 held (412 = 0 mod 4) and s raised by 1 (412 = 1 mod 137)", 412 == 3 * 137 + 1 and 412 % 4 == 0 and 412 % 137 == 1)
line("the E_s shift raises s by 1 mod 137 for every start address", all(((137 * q + s + 412) % 548) % 137 == (s + 1) % 137 for q in range(4) for s in range(137)))

print("\nRESULT " + ("PASS" if OK else "FAIL"))
sys.exit(0 if OK else 1)
