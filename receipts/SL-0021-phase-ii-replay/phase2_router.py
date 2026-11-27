import hashlib
import json
import random

MOD_548 = 548
MOD_2520 = 2520
MOD_JOINT = 345240

# Five orthogonal CRT idempotent generators for 345,240 = 8 * 137 * 9 * 5 * 7
E_O8  = 129465  # mod 8 = 1, others 0
E_S   = 83160   # mod 137 = 1, others 0
E_H9  = 191800  # mod 9 = 1, others 0  (= 548 * 350)
E_H5  = 138096  # mod 5 = 1, others 0  (= 548 * 252)
E_H7  = 147960  # mod 7 = 1, others 0  (= 548 * 270)

def encode_5d(o8: int, s: int, h9: int, h5: int, h7: int) -> int:
    return (
        E_O8 * (o8 % 8) +
        E_S  * (s  % 137) +
        E_H9 * (h9 % 9) +
        E_H5 * (h5 % 5) +
        E_H7 * (h7 % 7)
    ) % MOD_JOINT

def decode_5d(X: int) -> tuple:
    return (X % 8, X % 137, X % 9, X % 5, X % 7)


class HarmonicFiber:
    def __init__(self, n: int = 0, s: int = 0, k: int = 0):
        if not (0 <= s < 137):
            raise ValueError(f"s out of range: {s}")
        self.n, self.s, self.k = int(n), int(s), int(k)

    @property
    def c(self) -> int: return self.n // 4

    @property
    def q(self) -> int: return self.n % 4

    @property
    def u1(self) -> int: return 137 * self.q + self.s

    @property
    def X(self) -> int: return 137 * self.n + self.s

    @property
    def I0(self) -> int: return self.X - 137 * self.k

    @property
    def m2(self) -> int: return self.X % MOD_2520

    @property
    def joint_addr(self) -> int: return self.X % MOD_JOINT

    @property
    def super_lift(self) -> int: return self.X // MOD_JOINT

    @property
    def coords_5d(self) -> tuple: return decode_5d(self.X)

    def shift_X(self, delta_X: int) -> int:
        c_old = self.c
        X_new = self.X + delta_X
        c_new, u_new = divmod(X_new, MOD_548)
        self.n = 4 * c_new + (u_new // 137)
        self.s = u_new % 137
        return c_new - c_old

    def mirror(self):
        self.n = -self.n - (1 if self.s != 0 else 0)
        self.s = (137 - self.s) % 137
        self.k = -self.k

    def snapshot(self) -> dict:
        o8, s, h9, h5, h7 = self.coords_5d
        return {
            "head": f"{self.n},{self.s:03d},{self.k}",
            "5d": [o8, s, h9, h5, h7],
            "r4": o8 % 4,
            "u1": self.u1,
            "m2": self.m2,
            "J": self.joint_addr,
            "slift": self.super_lift,
            "I0": self.I0
        }


class FiveAxisHarmonicRouter:
    """
    8-fiber zero-curl router operating simultaneously over the 5 coprime
    harmonic axes (o8: Z/8Z, s: Z/137Z, h9: Z/9Z, h5: Z/5Z, h7: Z/7Z).
    """
    GENERATORS = {
        "o8": (E_O8, 8),
        "s":  (E_S,  137),
        "h9": (E_H9, 9),
        "h5": (E_H5, 5),
        "h7": (E_H7, 7),
    }

    def __init__(self, initial_5d=None):
        self.fibers = [HarmonicFiber() for _ in range(8)]
        if initial_5d is not None:
            for i, tup in enumerate(initial_5d):
                self.fibers[i].shift_X(encode_5d(*tup))
        self.trace = []
        self._hash = hashlib.sha256(b"FIVE-AXIS-HARMONIC-ROUTER-GENESIS").hexdigest()

    @property
    def global_I0_sum(self) -> int:
        return sum(f.I0 for f in self.fibers)

    def verify_zero_curl(self) -> bool:
        r = {(i, j): self.fibers[j].I0 - self.fibers[i].I0
             for i in range(8) for j in range(i + 1, 8)}
        return all(r[(i, j)] == r[(0, j)] - r[(0, i)]
                   for i in range(1, 8) for j in range(i + 1, 8))

    def _commit(self, op: str, meta: dict):
        if not self.verify_zero_curl():
            raise AssertionError(f"Zero-curl check failed on {op}")
        rec = json.dumps({
            "step": len(self.trace),
            "op": op,
            "meta": meta,
            "sum_I0": self.global_I0_sum,
            "heads": [f.snapshot()["head"] for f in self.fibers],
            "prev": self._hash
        }, sort_keys=True).encode("utf-8")
        self._hash = hashlib.sha256(rec).hexdigest()
        self.trace.append((op, self._hash))

    def route_axis_pair(self, axis: str, src: int, dst: int, step_mod: int):
        """
        Routes an exact integer step along `axis` from `src` to `dst` while
        conserving global I0 (delta_X_src + delta_X_dst = 0) and isolating
        all other 4 orthogonal coordinates on every node.
        """
        gen, mod = self.GENERATORS[axis]
        k = step_mod % mod
        if k > mod // 2:
            k -= mod  # signed minimal representative in [-floor(m/2), floor(m/2)]
        delta_X = k * gen
        dc_src = self.fibers[src].shift_X(delta_X)
        dc_dst = self.fibers[dst].shift_X(-delta_X)
        self._commit("route_axis_pair", {
            "axis": axis, "src": src, "dst": dst,
            "signed_step": k, "delta_X": delta_X,
            "dc_src": dc_src, "dc_dst": dc_dst
        })

    def route_parallel_bundle(self, src: int, dst: int, steps_by_axis: dict):
        """
        Simultaneously routes independent steps across multiple axes in a single
        atomic super-cycle impulse delta_X = sum(k_a * E_a), guaranteeing zero
        cross-talk between (o8, s, h9, h5, h7) and exact I0 conservation.
        """
        delta_X = 0
        applied = {}
        for axis, raw_step in steps_by_axis.items():
            gen, mod = self.GENERATORS[axis]
            k = raw_step % mod
            if k > mod // 2:
                k -= mod
            delta_X += k * gen
            applied[axis] = k
        dc_src = self.fibers[src].shift_X(delta_X)
        dc_dst = self.fibers[dst].shift_X(-delta_X)
        self._commit("route_parallel_bundle", {
            "src": src, "dst": dst, "applied": applied,
            "delta_X": delta_X, "dc_src": dc_src, "dc_dst": dc_dst
        })

    def global_mirror(self):
        for f in self.fibers:
            f.mirror()
        self._commit("global_mirror", {})


# --- Execution & Verification ---
# Initialize 8 fibers across the 4 color quadrants (r4 = 0,1,2,3 paired)
init_tuples = [
    (0,  10, 0, 0, 0),  # N0: r0 (Red)
    (1,  20, 1, 1, 1),  # N1: r1 (Lime)
    (2,  30, 2, 2, 2),  # N2: r2 (Cyan)
    (3,  40, 3, 3, 3),  # N3: r3 (Violet)
    (4,  50, 4, 4, 4),  # N4: r0 (Red, upper octant)
    (5,  60, 5, 0, 5),  # N5: r1 (Lime, upper octant)
    (6,  70, 6, 1, 6),  # N6: r2 (Cyan, upper octant)
    (7,  80, 7, 2, 0),  # N7: r3 (Violet, upper octant)
]

router = FiveAxisHarmonicRouter(init_tuples)
init_sum = router.global_I0_sum

# 1. Orthogonality isolation test: move h9 (ternary^2) on (N0, N4) and verify
#    that o8, s, h5, h7 AND u1 stay 100% frozen on both nodes!
before_n0 = router.fibers[0].snapshot()
before_n4 = router.fibers[4].snapshot()
router.route_axis_pair("h9", src=0, dst=4, step_mod=4)  # +4 mod 9
after_n0 = router.fibers[0].snapshot()
after_n4 = router.fibers[4].snapshot()

h9_isolation_ok = (
    before_n0["u1"] == after_n0["u1"] and
    before_n4["u1"] == after_n4["u1"] and
    before_n0["5d"][0] == after_n0["5d"][0] and
    before_n0["5d"][1] == after_n0["5d"][1] and
    before_n0["5d"][3] == after_n0["5d"][3] and
    before_n0["5d"][4] == after_n0["5d"][4] and
    after_n0["5d"][2] == (before_n0["5d"][2] + 4) % 9 and
    after_n4["5d"][2] == (before_n4["5d"][2] - 4) % 9
)

# 2. Parallel 5-axis bundle test: route simultaneously on all 5 axes in one step
b_src = router.fibers[1].coords_5d
b_dst = router.fibers[3].coords_5d
bundle = {"o8": 3, "s": -17, "h9": 2, "h5": -2, "h7": 3}
router.route_parallel_bundle(src=1, dst=3, steps_by_axis=bundle)
a_src = router.fibers[1].coords_5d
a_dst = router.fibers[3].coords_5d
mods = (8, 137, 9, 5, 7)
deltas = (3, -17, 2, -2, 3)
parallel_ok = all(
    a_src[idx] == (b_src[idx] + deltas[idx]) % mods[idx] and
    a_dst[idx] == (b_dst[idx] - deltas[idx]) % mods[idx]
    for idx in range(5)
)

# 3. 500-step randomized multi-axis stress run
rng = random.Random(345240)
axes_list = ["o8", "s", "h9", "h5", "h7"]
mirror_count = 0
for _ in range(500):
    choice = rng.random()
    if choice < 0.55:
        ax = rng.choice(axes_list)
        u, v = rng.sample(range(8), 2)
        st = rng.randint(-100, 100)
        router.route_axis_pair(ax, u, v, st)
    elif choice < 0.90:
        u, v = rng.sample(range(8), 2)
        b = {ax: rng.randint(-50, 50) for ax in axes_list}
        router.route_parallel_bundle(u, v, b)
    else:
        router.global_mirror()
        mirror_count += 1

expected_sum = -init_sum if (mirror_count % 2 == 1) else init_sum
sum_ok = (router.global_I0_sum == expected_sum)

print("H9_ISOLATION_OK:", h9_isolation_ok)
print("PARALLEL_5D_BUNDLE_OK:", parallel_ok)
print("GLOBAL_I0_PARITY_OK:", sum_ok, "INIT_SUM:", init_sum, "FINAL_SUM:", router.global_I0_sum, "MIRRORS:", mirror_count)
print("TOTAL_STEPS:", len(router.trace), "FINAL_CHAIN_HASH:", router._hash)
for idx, f in enumerate(router.fibers):
    print(f"N{idx}:", json.dumps(f.snapshot()))
