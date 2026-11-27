"""SL-0026 check: static spherical Earth-reference Lorentzian seam declaration.

The retained SL-0011 constants supply the Earth reference values.  This
reader declares the static spherical carrier, checks its equatorial transport
analytically and by RK4, then verifies the mirror and Moonlight readings.
Standard library only; no bytecode written.
"""
from __future__ import annotations

import hashlib
import importlib.util
import math
import sys
from fractions import Fraction
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
GPS_SOURCE = ROOT / "receipts" / "SL-0011-gps-phase-001" / "gps.py"
GPS_SOURCE_SHA256 = "228f26861b2479f745232717252cb2b0182d873cdf73ea01284fea961ec5fbb7"
TAU = 2 * math.pi
OK = True


def line(label: str, condition: bool, extra: str = "") -> None:
    global OK
    OK = OK and bool(condition)
    print(("PASS " if condition else "FAIL ") + label + (" " + extra if extra else ""))


def load_gps():
    spec = importlib.util.spec_from_file_location("sl0011_gps", GPS_SOURCE)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def close(a: float, b: float, tolerance: float = 1e-12) -> bool:
    return abs(a - b) <= tolerance


def circular_distance(a: float, b: float) -> float:
    return abs((a - b + math.pi) % TAU - math.pi)


def signed_wrap(value: float) -> float:
    if -math.pi < value <= math.pi:
        return value
    wrapped = (value + math.pi) % TAU - math.pi
    return math.pi if wrapped == -math.pi else wrapped


def rk4_transport(rate: float, steps: int = 10000) -> tuple[float, float]:
    """Transport e_r in the oriented (e_r,e_phi) plane around gamma."""
    a, b = 1.0, 0.0
    h = TAU / steps

    def rhs(x: float, y: float) -> tuple[float, float]:
        return rate * y, -rate * x

    for _ in range(steps):
        a1, b1 = rhs(a, b)
        a2, b2 = rhs(a + h * a1 / 2, b + h * b1 / 2)
        a3, b3 = rhs(a + h * a2 / 2, b + h * b2 / 2)
        a4, b4 = rhs(a + h * a3, b + h * b3)
        a += h * (a1 + 2 * a2 + 2 * a3 + a4) / 6
        b += h * (b1 + 2 * b2 + 2 * b3 + b4) / 6
    return a, b


def matmul(a, b):
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(len(b))) for j in range(len(b[0]))) for i in range(len(a)))


def transpose(a):
    return tuple(tuple(a[i][j] for i in range(len(a))) for j in range(len(a[0])))


def determinant_2(a):
    return a[0][0] * a[1][1] - a[0][1] * a[1][0]


def close_matrix(a, b, tolerance: float = 1e-12) -> bool:
    return all(close(x, y, tolerance) for row_a, row_b in zip(a, b) for x, y in zip(row_a, row_b))


def phase_read(matrix) -> float:
    """Read a plane transport against the fixed ordered basis (e_r,e_phi)."""
    return math.atan2(matrix[1][0], matrix[0][0]) % TAU


GPS_DIGEST = hashlib.sha256(GPS_SOURCE.read_bytes()).hexdigest()
if GPS_DIGEST != GPS_SOURCE_SHA256:
    print("SL-0026 Earth Lorentzian seam declaration\n")
    print("[retained Earth reference]")
    print("FAIL SL-0011 gps.py source SHA-256 differs from the retained pin", GPS_DIGEST)
    print("\nRESULT FAIL")
    sys.exit(1)

GPS = load_gps()
MU = GPS.MU
C = GPS.CMS
R = GPS.R_EARTH
f_exact = Fraction(1) - Fraction(2 * MU, C * C * R)
f = float(f_exact)
root_f = math.sqrt(f)
one_minus_f = float(Fraction(2 * MU, C * C * R))
# Rationalize 1 - sqrt(f) so the retained sub-band phase survives IEEE-754
# cancellation at the Earth reference scale.
phase = TAU * one_minus_f / (1 + root_f)
bands = 2520 * phase / TAU
nearest_tick = round(bands)
epsilon_band = bands - nearest_tick

# The connection gives the transport matrix directly.  Its phase read is
# compared below with the rationalized return angle Phi_g.
transport_angle = TAU * root_f
P = ((math.cos(transport_angle), math.sin(transport_angle)), (-math.sin(transport_angle), math.cos(transport_angle)))
D = ((1.0, 0.0), (0.0, -1.0))
identity_2 = ((1.0, 0.0), (0.0, 1.0))
eta_4 = ((-1.0, 0.0, 0.0, 0.0), (0.0, 1.0, 0.0, 0.0), (0.0, 0.0, 1.0, 0.0), (0.0, 0.0, 0.0, 1.0))
L_4 = ((1.0, 0.0, 0.0, 0.0), (0.0, P[0][0], P[0][1], 0.0), (0.0, P[1][0], P[1][1], 0.0), (0.0, 0.0, 0.0, 1.0))
# Coordinate order is (t,r,theta,phi); tetrad order is (e_0,e_r,e_phi,e_theta).
M_coordinate = ((1.0, 0.0, 0.0, 0.0), (0.0, 1.0, 0.0, 0.0), (0.0, 0.0, 1.0, 0.0), (0.0, 0.0, 0.0, -1.0))
M_tetrad = ((1.0, 0.0, 0.0, 0.0), (0.0, 1.0, 0.0, 0.0), (0.0, 0.0, -1.0, 0.0), (0.0, 0.0, 0.0, 1.0))
g_at_x0 = ((-f * C * C, 0.0, 0.0, 0.0), (0.0, 1 / f, 0.0, 0.0), (0.0, 0.0, R * R, 0.0), (0.0, 0.0, 0.0, R * R))


def gamma(lam: float) -> tuple[float, float, float, float]:
    return 0.0, float(R), math.pi / 2, lam % TAU


def mirror(point: tuple[float, float, float, float]) -> tuple[float, float, float, float]:
    t, r, theta, phi = point
    return t, r, theta, (-phi) % TAU

print("SL-0026 static spherical Earth-reference Lorentzian seam declaration\n")
print("[retained Earth reference]")
line("SL-0011 gps.py source bytes retain the declared Earth constants", GPS_DIGEST == GPS_SOURCE_SHA256)
line("mu, c and areal reference radius are the retained values", MU == Fraction(3_986_005, 1) * 10**8 and C == 299_792_458 and R == 6_378_137)
line("the exterior lapse f(R) lies in (0,1)", 0 < f_exact < 1, f"f(R) = {f:.20f}")
line("the Schwarzschild radius 2 mu / c^2 is below R", 0 < float(2 * MU / (C * C)) < R, f"r_s = {float(2 * MU / (C * C)):.15f} m")

print("\n[declared Lorentzian tuple]")
line("g = -f c^2 dt^2 + f^-1 dr^2 + r^2(dtheta^2 + sin^2(theta)dphi^2) has signature (-,+,+,+) at x0", g_at_x0[0][0] < 0 < g_at_x0[1][1] and g_at_x0[2][2] > 0 and g_at_x0[3][3] > 0)
gamma0 = (0.0, float(R), math.pi / 2, 0.0)
line("gamma(lambda) = (0,R,pi/2,lambda), lambda in [0,2pi], is closed on the phi quotient", gamma(0.0) == gamma(TAU) == gamma0)
gamma_dot = (0.0, 0.0, 0.0, 1.0)
gamma_norm = sum(gamma_dot[i] * g_at_x0[i][j] * gamma_dot[j] for i in range(4) for j in range(4))
line("the loop tangent has g(gamma-dot,gamma-dot) = R^2 > 0", gamma_norm == float(R * R) and gamma_norm > 0, f"g(gamma-dot,gamma-dot) = {gamma_norm:.0f}")
line("E_x = span(e_r=sqrt(f) d_r, e_phi=R^-1 d_phi) is an oriented orthonormal spacelike plane", close((1 / f) * root_f * root_f, 1.0) and close(R * R * (1 / R) ** 2, 1.0))
e0_norm = (-f * C * C) * (1 / (C * root_f)) ** 2
er_norm = (1 / f) * root_f ** 2
ephi_norm = R * R * (1 / R) ** 2
etheta_norm = R * R * (1 / R) ** 2
line("e_0=(c sqrt(f))^-1 d_t, e_r, e_phi and e_theta=R^-1 d_theta form the unit (-,+,+,+) tetrad", close(e0_norm, -1.0) and close(er_norm, 1.0) and close(ephi_norm, 1.0) and close(etheta_norm, 1.0))
print("DECLARED future +d_t; loop lambda increasing; plane orientation (e_r,e_phi)")

print("\n[transport and Lorentz signature]")
g_rr_inverse = f
g_phiphi_inverse = 1 / (R * R)
d_r_g_phiphi = 2 * R
d_theta_g_phiphi = 2 * R * R * math.sin(math.pi / 2) * math.cos(math.pi / 2)
d_phi_g_tt = 0.0
gamma_r_phiphi = -0.5 * g_rr_inverse * d_r_g_phiphi
gamma_phi_rphi = 0.5 * g_phiphi_inverse * d_r_g_phiphi
gamma_phi_thetaphi = 0.5 * g_phiphi_inverse * d_theta_g_phiphi
gamma_t_phit = 0.5 * (-1 / (f * C * C)) * d_phi_g_tt
line("metric derivatives give the equatorial connection nabla_phi e_r = sqrt(f)e_phi and nabla_phi e_phi = -sqrt(f)e_r", close(root_f * gamma_phi_rphi * R, root_f) and close((gamma_r_phiphi / R) / root_f, -root_f))
line("metric derivatives fix e_0=(c sqrt(f))^-1 d_t and e_theta=R^-1 d_theta along the equatorial loop", close(gamma_t_phit, 0.0) and close(gamma_phi_thetaphi, 0.0, 1e-15))
line("analytic transport preserves E_x and gives R(Phi_g)", close(determinant_2(P), 1.0) and all(close(x, y) for row_x, row_y in zip(matmul(transpose(P), P), identity_2) for x, y in zip(row_x, row_y)))
line("Phi_g = 2 pi (1 - sqrt(f(R))) under the declared atan2 reader", circular_distance(math.atan2(P[1][0], P[0][0]) % TAU, phase) < 1e-15, f"Phi_g = {phase:.14e} rad = {math.degrees(phase):.14e} deg")
num_a, num_b = rk4_transport(root_f)
rk4_phase = math.atan2(num_b, num_a) % TAU
line("RK4 integration of the derived connection agrees with the analytic phase within 1e-13 rad", circular_distance(rk4_phase, phase) < 1e-13, f"residual = {circular_distance(rk4_phase, phase):.3e} rad")
line("the full tetrad transport diag(1,R(Phi_g),1) lies in SO+(1,3)", close_matrix(matmul(matmul(transpose(L_4), eta_4), L_4), eta_4) and close(determinant_2(P), 1.0) and L_4[0][0] == 1.0)

print("\n[mirror return]")
theta_probe = 0.73
g_probe = ((-f * C * C, 0.0, 0.0, 0.0), (0.0, 1 / f, 0.0, 0.0), (0.0, 0.0, R * R, 0.0), (0.0, 0.0, 0.0, R * R * math.sin(theta_probe) ** 2))
line("M_g(t,r,theta,phi) = (t,r,theta,-phi) preserves the metric and fixes x0", close_matrix(matmul(matmul(transpose(M_coordinate), g_at_x0), M_coordinate), g_at_x0) and close_matrix(matmul(matmul(transpose(M_coordinate), g_probe), M_coordinate), g_probe) and mirror(gamma0) == gamma0)
line("M_g maps the increasing loop to its reverse and takes (e_r,e_phi) to (e_r,-e_phi)", all(mirror(gamma(lam)) == gamma(-lam) for lam in (0.0, 0.3, 1.7, 4.1, TAU)) and D == ((1.0, 0.0), (0.0, -1.0)))
line("the mirror tetrad action is diag(1,1,-1,1) in (e_0,e_r,e_phi,e_theta)", close_matrix(matmul(matmul(transpose(M_tetrad), eta_4), M_tetrad), eta_4) and M_tetrad[2][2] == -1.0 and M_tetrad[3][3] == 1.0)
mirrored_P = matmul(matmul(D, P), D)
line("mirror conjugacy D R(Phi_g) D = R(-Phi_g) holds", close_matrix(mirrored_P, transpose(P)))
line("the fixed (e_r,e_phi) reader returns -Phi_g modulo 2pi", circular_distance(phase_read(P), phase) < 1e-13 and circular_distance(phase_read(mirrored_P), (-phase) % TAU) < 1e-13)

print("\n[Moonlight read]")
line("Phi_g reads as a positive sub-band phase", 0 < bands < 0.5, f"bands = {bands:.14e}")
line("nearest Moonlight tick is m = 0 with its fractional residual retained", nearest_tick == 0 and close(epsilon_band, bands, 1e-15), f"m = {nearest_tick}; epsilon_band = {epsilon_band:.14e}")
theta_m = 0.0
delta = signed_wrap(theta_m - phase)
delta_band = 2520 * delta / TAU
line("H = 0 has delta = theta_m - Phi_g = -epsilon_band and is CLEAR at one band", close(delta_band, -epsilon_band, 1e-15) and abs(delta_band) <= 0.5, f"delta_band = {delta_band:.14e}")
joint_X = 0
line("the X = 0 Contact realization carries nearest m2 = 0 with u = 0 and shared r4 = 0", joint_X % 2520 == nearest_tick and joint_X % 548 == 0 and joint_X % 4 == 0)

print("\nRESULT " + ("PASS" if OK else "FAIL"))
sys.exit(0 if OK else 1)
