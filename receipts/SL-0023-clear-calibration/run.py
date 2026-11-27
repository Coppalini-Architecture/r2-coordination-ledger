"""SL-0023 CLEAR calibration run: reference first, difference second, correction third, receipt last.
Standard library only; no bytecode written. Prints PASS/FAIL lines, the receipt, and RESULT PASS|FAIL."""
from __future__ import annotations

import hashlib
import json
import math
import sys
from fractions import Fraction
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
OK = True
TAU = 2 * math.pi


def line(label, cond, extra=""):
    global OK
    OK = OK and bool(cond)
    print(("PASS " if cond else "FAIL ") + label + (" " + extra if extra else ""))


def wrap(x):
    y = (x + math.pi) % TAU - math.pi
    return math.pi if y == -math.pi else y


def rnd(x, n=9):
    return float(f"{x:.{n}f}") + 0.0


print("SL-0023 CLEAR calibration run\n")

# 1. Reference, fixed before any reading ------------------------------------------------------------------------------
REF = {
    "frame": "WGS-84 geodetic (a = 6378137 m, 1/f = 298.257223563); the Earth-referenced coordinate field of GPS and maps",
    "reference_coordinate": {"lat_geodetic_deg": 51.4778, "lon_deg": 0.0, "height_m": 0, "status": "declared, not surveyed"},
    "timestamp": "2026-11-27T22:13:42Z",
    "time_standard": "UTC; a label of the read. The phase procedure below is static and reads no clock or relativistic term",
    "E_x": "tangent plane of the ellipsoid at the reference coordinate; positive-definite induced metric (spacelike), holonomy-invariant because the surface is 2-dimensional",
    "orientation": "loop counterclockwise seen from the outward normal; angle read toward outward normal x vector; start vector local north",
    "path_gamma": "the parallel of geodetic latitude 51.4778 deg, from longitude 0 eastward through 2 pi, based at longitude 0",
    "M_g": "reflection z -> -z of the ellipsoid (an orientation-reversing isometry of WGS-84)",
    "reader": "Moonlight lattice of SL-0022: 2520 bands per turn, one band 1/7 degree; reader resolution one band",
    "CLEAR": "|delta| <= 1/2 band, i.e. delta rounds to band 0; the unrounded delta is retained",
}
phi0 = math.radians(REF["reference_coordinate"]["lat_geodetic_deg"])
print("[reference]")
for k, v in REF.items():
    print(f"  {k}: {v}")

# 2. Phi_g by the declared procedure -------------------------------------------------------------------------------------
print("\n[Phi_g: Levi-Civita transport around gamma, E_x the tangent plane]")
Phi_g = TAU * (1 - math.sin(phi0))
band_Phi = 2520 * Phi_g / TAU


def transport(lat, sign=1, N=20000, a=6378137.0, f=1 / 298.257223563):
    """RK4 parallel transport on the ellipsoid along the parallel of geodetic latitude lat. The surface point is
    r(lam) = (N cos lat cos lam, N cos lat sin lam, N (1 - e2) sin lat); only the surface normal n(lam) enters
    D v / d lam = v' - (v'.n) n = 0, i.e. v' = -(v . n') n. Returns the signed angle toward n x v0."""
    sl, cl = math.sin(lat), math.cos(lat)
    n = lambda p: (cl * math.cos(p), cl * math.sin(p), sl)
    dn = lambda p: (-cl * math.sin(p), cl * math.cos(p), 0.0)
    fn = lambda p, v: tuple(-sum(x * y for x, y in zip(v, dn(p))) * c for c in n(p))
    v0 = (-sl, 0.0, cl)                            # local north at longitude 0
    v, h, p = v0, sign * TAU / N, 0.0
    for _ in range(N):
        k1 = fn(p, v)
        k2 = fn(p + h / 2, tuple(x + h / 2 * y for x, y in zip(v, k1)))
        k3 = fn(p + h / 2, tuple(x + h / 2 * y for x, y in zip(v, k2)))
        k4 = fn(p + h, tuple(x + h * y for x, y in zip(v, k3)))
        v = tuple(x + h / 6 * (b + 2 * c + 2 * d + e) for x, b, c, d, e in zip(v, k1, k2, k3, k4))
        p += h
    nn = n(0.0)
    cross = (nn[1] * v0[2] - nn[2] * v0[1], nn[2] * v0[0] - nn[0] * v0[2], nn[0] * v0[1] - nn[1] * v0[0])
    # n x v0 is the direction 90 degrees ahead of v0; the angle of v is read from v0 toward that direction
    return math.atan2(sum(x * y for x, y in zip(cross, v)), sum(x * y for x, y in zip(v0, v)))


num = transport(phi0)
line("closed form Phi_g = 2 pi (1 - sin phi) (Gauss map: K dA = cos phi dphi dlam on an ellipsoid of revolution, so a and f do not enter)",
     abs(Phi_g - 1.367429117) < 1e-9, f"Phi_g = {rnd(Phi_g)} rad = {rnd(math.degrees(Phi_g))} deg = band address {rnd(band_Phi, 6)}")
line("independent RK4 transport along the declared parallel agrees with the closed form within 1e-8 rad",
     abs(wrap(num - Phi_g)) < 1e-8)
line("the mirror M_g (latitude -51.4778, same outward orientation) gives -Phi_g mod 2 pi",
     abs(wrap(transport(-phi0) + Phi_g)) < 1e-8)
line("reversing the loop reverses Phi_g", abs(wrap(transport(phi0, sign=-1) + Phi_g)) < 1e-8)

# 3. Before packet and reading ---------------------------------------------------------------------------------------------
print("\n[before packet and the read]")
L, C, H0 = Fraction(31, 100), Fraction(72, 100), Fraction(273)
m0 = 7 * H0
theta_l0 = TAU * float(H0) / 360
theta_m0 = -theta_l0
delta0 = wrap(theta_m0 - Phi_g)
d0_band = 2520 * delta0 / TAU
line("before packet (t, L, C, H) = (2, .31, .72, 273): theta_l = 4.764748858, theta_m = -4.764748858, m = 7H = 1911, eps_band = 0",
     rnd(theta_l0) == 4.764748858 and rnd(theta_m0) == -4.764748858 and m0 == 1911)
line("delta before = wrap(theta_m - Phi_g)", abs(d0_band - 60.564580) < 1e-6, f"= {rnd(delta0)} rad = {rnd(math.degrees(delta0))} deg = {rnd(d0_band, 6)} band")
line("delta before exceeds the reader resolution (> 1/2 band): not CLEAR", abs(d0_band) > 0.5)

# 4. Tune the local H only; re-read after each correction ----------------------------------------------------------------
print("\n[correction: H only, in whole bands; reference, path, orientation and reader unchanged]")
m, step, d_band = int(m0), 0, d0_band
while abs(d_band) > 0.5 and step < 5:
    corr = int(math.floor(d_band + 0.5)) if d_band >= 0 else -int(math.floor(-d_band + 0.5))
    m += corr
    step += 1
    theta_l = TAU * (m / 7) / 360
    d_band = 2520 * wrap(-theta_l - Phi_g) / TAU
    print(f"  step {step}: correction {corr:+d} band, m = {m}, H = {m}/7, delta = {rnd(d_band, 6)} band")
H1 = Fraction(m, 7)
theta_l1 = TAU * float(H1) / 360
delta1 = wrap(-theta_l1 - Phi_g)
line("one correction suffices: +61 band takes m from 1911 to 1972, H from 273 to 1972/7 = 281.714285714 deg", step == 1 and m == 1972)
line("delta after = wrap(theta_m - Phi_g)", abs(d_band + 0.435420) < 1e-6 and abs((-1972 - band_Phi + 1260) % 2520 - 1260 - d_band) < 1e-9, f"= {rnd(delta1)} rad = {rnd(math.degrees(delta1))} deg = {rnd(d_band, 6)} band")
line("CLEAR at the declared reader resolution: |delta| <= 1/2 band, delta reads as band 0", abs(d_band) <= 0.5)

# 5. Residual identified --------------------------------------------------------------------------------------------------
print("\n[residual]")
frac = band_Phi - round(band_Phi)
line("the residual equals minus the off-lattice part of Phi_g's band address: Phi_g = 548.435420 band, delta after = -0.435420 band",
     abs(d_band - (-(band_Phi - 548))) < 1e-9 and rnd(band_Phi, 6) == 548.435420)
line("the packet is lattice-exact (m = 1972, eps_band = 0); the residual belongs to the declared reference, whose Phi_g is not a lattice point",
     m == 1972)
line("residual retained unrounded", rnd(d_band, 9) == -0.435420402 and rnd(math.degrees(delta1), 9) == -0.062202915, f"delta after = {rnd(math.degrees(delta1), 9)} deg = {rnd(d_band, 9)} band")
line("the H that would make delta zero is 360 - Phi_g = 281.652082800 deg, off the lattice (m = 1971.564580); it is not applied",
     rnd((360 - math.degrees(Phi_g)) % 360, 9) == 281.6520828 and rnd(7 * ((360 - math.degrees(Phi_g)) % 360), 6) == 1971.56458)

# 6. The live instrument ----------------------------------------------------------------------------------------------------
print("\n[Mirror I^-1 adapter v0.1, live page, node clear-cal-001: current H 273, corrected H 281.7142857143]")
def xyz(L_, C_, H_):
    t = TAU * H_ / 360
    return (C_ * math.cos(t), C_ * math.sin(t), 2 * L_ - 1, t)
def hh(x, y, z, t):
    return y * math.exp(-1.5 * math.sqrt(x * x + y * y + z * z)) * math.sin(2 * t) / (4 * math.pi)
a, b = xyz(0.31, 0.72, 273.0), xyz(0.31, 0.72, 281.7142857143)
d = [b[i] - a[i] for i in range(3)]
eta = sum(v * v for v in d)
line("page before: heavy_horizon(C) 0.001763626, eta(delta,delta) 0.011968672, residual 0.109401427 (recomputed from the declared bridge)",
     rnd(hh(*a)) == 0.001763626 and rnd(eta) == 0.011968672 and rnd(math.sqrt(eta)) == 0.109401427)
line("page after: heavy_horizon(C) 0.006577773, heavy_horizon(M) -0.006577773, eta 0, residual 0; R7 read H 78.285714286, theta 4.916841836",
     rnd(hh(*b)) == 0.006577773 and rnd(hh(b[0], b[1], b[2], -b[3])) == -0.006577773 and rnd(360 - 281.7142857143) == 78.285714286 and rnd(b[3], 9) == 4.916841836)
print("RETAINED page notebook as displayed: 4 receipts #001-#004, chain #001 21560e56b7528e70 ... #004 32eca110882d9154; verifier PASS 1120 kernel relations + 4 retained notebook receipts; EXPORT RECEIPT not run in this session")
print("RETAINED the page's eta and residual compare packets in (t,x,y,z); the seam delta is read from Phi_g, not from them")

# 7. Receipt --------------------------------------------------------------------------------------------------------------------
print("\n[receipt]")
prev = hashlib.sha256((ROOT / "ledger" / "SL-0022-sphere-seam-witness.md").read_bytes()).hexdigest()
payload = {
    "schema": "clear-calibration/001",
    "reference": REF,
    "before": {"t": 2, "L": 0.31, "C": 0.72, "H_deg": 273, "theta_l": rnd(theta_l0), "theta_m": rnd(theta_m0), "m": 1911, "eps_band": 0},
    "Phi_g": {"rad": rnd(Phi_g), "deg": rnd(math.degrees(Phi_g)), "band": rnd(band_Phi, 6), "procedure": "2 pi (1 - sin lat_geodetic); RK4 transport agrees within 1e-8"},
    "delta_before": {"rad": rnd(delta0), "deg": rnd(math.degrees(delta0)), "band": rnd(d0_band, 6)},
    "correction": {"coordinate": "H", "bands": 61, "from_m": 1911, "to_m": 1972},
    "after": {"t": 2, "L": 0.31, "C": 0.72, "H_deg": "1972/7", "theta_l": rnd(theta_l1), "theta_m": rnd(-theta_l1), "m": 1972, "eps_band": 0},
    "delta_after": {"rad": rnd(delta1), "deg": rnd(math.degrees(delta1)), "band": rnd(d_band, 6)},
    "residual": "delta after = -(0.435420 band): the off-lattice part of Phi_g, retained",
    "state": "CLEAR at one band",
    "reader": "Mirror I^-1 adapter v0.1 live page + receipts/SL-0022-sphere-seam-witness/check.py conventions + receipts/SL-0023-clear-calibration/run.py",
    "prev": prev,
}
blob = json.dumps(payload, sort_keys=True, separators=(",", ":"))
receipt = hashlib.sha256(blob.encode()).hexdigest()
print(json.dumps(payload, sort_keys=True, indent=1))
print("receipt", receipt)
line("predecessor is the SHA-256 of ledger/SL-0022-sphere-seam-witness.md", len(prev) == 64, prev)
line("receipt = SHA-256 of the canonical payload (sorted keys, no spaces)", len(receipt) == 64, receipt)
line("only H was tuned: the before and after packets differ in H alone",
     all(payload["before"][k] == payload["after"][k] for k in ("t", "L", "C")) and payload["before"]["H_deg"] != payload["after"]["H_deg"])
print("\nRESULT " + ("PASS" if OK else "FAIL"))
sys.exit(0 if OK else 1)
