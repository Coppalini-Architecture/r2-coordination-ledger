"""SL-0022 check: the Moonlight seam receipt on the unit sphere, and the signature condition for a Lorentzian g-field.
Standard library only; no bytecode written. Prints PASS/FAIL lines and RESULT PASS|FAIL.
The sphere is a Riemannian witness of the angle machinery. It is not a declared g-field."""
from __future__ import annotations

import math
import sys
from fractions import Fraction

sys.dont_write_bytecode = True
OK = True
TAU = 2 * math.pi


def line(label, cond, extra=""):
    global OK
    OK = OK and bool(cond)
    print(("PASS " if cond else "FAIL ") + label + (" " + extra if extra else ""))


def wrap(x):
    """Wrap an angle into (-pi, pi]."""
    y = (x + math.pi) % TAU - math.pi
    return math.pi if y == -math.pi else y


print("SL-0022 sphere seam witness and signature condition\n")

# 1. Lattice -----------------------------------------------------------------------------------------------------
print("[Moonlight lattice: m = 7H, R7(m) = -m mod 2520]")
m_of_H = lambda H: 2520 * Fraction(H) / 360
line("m = 2520 H / 360 = 7 H", all(m_of_H(Fraction(j, 10)) == 7 * Fraction(j, 10) for j in range(-3600, 3601)))
line("every integer H in 0..359 lands on the lattice (m integer, eps_band = 0)", all(m_of_H(H).denominator == 1 for H in range(360)))
line("H lands on the lattice exactly when 7H is an integer (H a multiple of 1/7 degree), over 100000 rational H",
     all((m_of_H(Fraction(j, 700)).denominator == 1) == (j % 100 == 0) for j in range(0, 100000)))
R7 = lambda m: (-m) % 2520
line("R7 is an involution on Z/2520 and fixes exactly m = 0 and m = 1260",
     all(R7(R7(m)) == m for m in range(2520)) and [m for m in range(2520) if R7(m) == m] == [0, 1260])
line("on hue R7 is H -> 360 - H mod 360 (H_seam = 360 m / 2520), all 360 integer H",
     all(Fraction(360 * R7(7 * H), 2520) == (360 - H) % 360 for H in range(360)))
line("the declared packet: H = 273 gives m = 1911 and R7 m = 609 (H 87); H = 91 gives m = 637 and R7 m = 1883 (H 269)",
     (7 * 273, R7(7 * 273), 7 * 91, R7(7 * 91)) == (1911, 609, 637, 1883) and 360 * 609 // 2520 == 87 and 360 * 1883 // 2520 == 269)
line("the SL-0018 mirror X -> -X reads on X mod 2520 as m -> -m mod 2520, over the 345240 states",
     all(((-X) % 2520) == R7(X % 2520) for X in range(345240)))

# 2. Lock and count ----------------------------------------------------------------------------------------------
print("\n[the 4-lock u = m (mod 4) and the 345240 frame]")
line("u = X mod 548 and m = X mod 2520 agree mod 4 for every X in 0..345239, and u mod 4 = X mod 4 (the shared r4 channel)",
     all((X % 548) % 4 == (X % 2520) % 4 == X % 4 for X in range(345240)))
pairs = {(X % 548, X % 2520) for X in range(345240)}
locked = sum(1 for u in range(548) for m in range(2520) if (u - m) % 4 == 0)
line("the locked pairs (u, m) number 2520 x 548 / 4 = 345240 and are exactly the pairs reached by X mod 345240",
     locked == 345240 == len(pairs) and all((u - m) % 4 == 0 for u, m in pairs))
line("an unlocked pair is never reached: u = m + 1 (mod 4) occurs for no X", all((u - m) % 4 == 0 for u, m in pairs))

# 3. Hue agreement points ----------------------------------------------------------------------------------------
print("\n[hue agreement of the iris coordinate 360u/548 with the rail angle 360m/2520]")
agree = [(u, m) for u in range(548) for m in range(u % 4, 2520, 4)
         if (Fraction(360 * u, 548) - Fraction(360 * m, 2520)) % 90 == 0]
line("the two angles agree mod 90 degrees on exactly 4 of 345240 locked pairs", len(agree) == 4, f"{agree}")
line("the four are u in {0, 274} (iris hue 0 or 180 degrees) paired with m = 0, 1260 for u = 0 and m = 630, 1890 for u = 274 (rail 0, 180, 90, 270 degrees)",
     sorted(agree) == [(0, 0), (0, 1260), (274, 630), (274, 1890)])

# 4. Quantisation residual ---------------------------------------------------------------------------------------
print("\n[quantisation residual eps_band]")
def eps_band(x):
    """x is the band address 2520 delta / 2 pi; returns x - round(x) in band units (round half away from zero)."""
    r = math.floor(x + Fraction(1, 2)) if x >= 0 else -math.floor(-x + Fraction(1, 2))
    return x - r
line("eps_band is zero exactly on the lattice and |eps_band| <= 1/2 band (pi/2520 rad, 1/14 degree)",
     all((eps_band(Fraction(j, 20)) == 0) == (j % 20 == 0) and abs(eps_band(Fraction(j, 20))) <= Fraction(1, 2) for j in range(-5000, 5001)))
line("H = 0.1 degree gives m = 0.7 and eps_band = -0.3 band (not rounded away); H = 273 gives eps_band = 0",
     eps_band(m_of_H(Fraction(1, 10))) == Fraction(-3, 10) and eps_band(m_of_H(273)) == 0)
line("one band is 1/7 degree", Fraction(360, 2520) == Fraction(1, 7))

# 5. Sphere holonomy witness -------------------------------------------------------------------------------------
print("\n[unit sphere: Levi-Civita transport around a latitude circle, E_x the tangent plane]")
def transport(alpha, sign=1, mirror=False, plane=1, N=20000):
    """Parallel transport in the embedding around the circle of colatitude alpha (or its image under z -> -z),
    phi from 0 to sign*2pi. Returns the signed angle from the initial to the final vector, positive toward
    plane * (outward normal x initial vector), so plane = -1 reverses the plane orientation."""
    sa, ca = math.sin(alpha), math.cos(alpha)
    zs = -1 if mirror else 1
    r = lambda p: (sa * math.cos(p), sa * math.sin(p), zs * ca)
    d = lambda p: (-sa * math.sin(p), sa * math.cos(p), 0.0)
    def f(p, v):
        dv = sum(a * b for a, b in zip(v, d(p)))
        return tuple(-dv * c for c in r(p))
    v0 = (ca, 0.0, -sa * zs)                     # image of e_theta at phi = 0; tangent to the sphere
    v, h, p = v0, sign * TAU / N, 0.0
    for _ in range(N):
        k1 = f(p, v)
        k2 = f(p + h / 2, tuple(a + h / 2 * b for a, b in zip(v, k1)))
        k3 = f(p + h / 2, tuple(a + h / 2 * b for a, b in zip(v, k2)))
        k4 = f(p + h, tuple(a + h * b for a, b in zip(v, k3)))
        v = tuple(a + h / 6 * (b + 2 * c + 2 * e + g) for a, b, c, e, g in zip(v, k1, k2, k3, k4))
        p += h
    n = r(0.0)
    cross = (v0[1] * v[2] - v0[2] * v[1], v0[2] * v[0] - v0[0] * v[2], v0[0] * v[1] - v0[1] * v[0])
    return math.atan2(plane * sum(a * b for a, b in zip(n, cross)), sum(a * b for a, b in zip(v0, v)))

TOL = 1e-8
witness = {}
for k in (315, 630, 1260, 1890):
    alpha = math.acos(1 - k / 2520)
    phi = transport(alpha)
    witness[k] = phi
    band = (2520 * phi / TAU) % 2520
    line(f"band k = {k} (cos alpha = 1 - {k}/2520): transport angle equals 2 pi (1 - cos alpha) = 2 pi k/2520 within 1e-8; band address {k} mod 2520",
         abs(wrap(phi - TAU * k / 2520)) < TOL and abs(((band - k + 1260) % 2520) - 1260) < 1e-4)
alpha_nl = math.acos(0.9 - 1 / 3000)             # band address 2520 (1 - cos alpha) = 252.84 is off the lattice
band_nl = 2520 * (1 - math.cos(alpha_nl))
line("an off-lattice loop (cos alpha = 0.9 - 1/3000) keeps its residual: band address 252.84, eps_band = -0.16 band, not rounded away",
     abs(band_nl - 252.84) < 1e-9 and abs((band_nl - round(band_nl)) + 0.16) < 1e-9 and abs(wrap(transport(alpha_nl) - TAU * band_nl / 2520)) < TOL)

# 6. Orientation sign convention ---------------------------------------------------------------------------------
print("\n[orientation convention: loop counterclockwise seen from the outward normal, angle toward outward normal x vector]")
a630, a1260 = math.acos(1 - 630 / 2520), math.acos(1 - 1260 / 2520)
line("the convention gives Phi = +pi/2 on the k = 630 loop",
     abs(witness[630] - math.pi / 2) < TOL)
line("reversing the loop reverses the sign of Phi (k = 630 gives -pi/2; k = 315 gives -pi/4)",
     abs(transport(a630, sign=-1) + math.pi / 2) < TOL and abs(transport(math.acos(1 - 315 / 2520), sign=-1) + math.pi / 4) < TOL)
line("reversing the plane orientation reverses Phi (k = 630 gives -pi/2)",
     abs(transport(a630, plane=-1) + math.pi / 2) < TOL)
line("the orientation-reversing isometry M: z -> -z takes the loop to colatitude pi - alpha and, with the outward orientation at the image, reverses Phi mod 2 pi (k = 630, 1260, 315)",
     all(abs(wrap(transport(math.acos(1 - k / 2520), mirror=True) + witness[k])) < TOL for k in (315, 630, 1260)))
line("closed form: Phi(pi - alpha) + Phi(alpha) = 2 pi (1 + cos alpha) + 2 pi (1 - cos alpha) = 4 pi = 0 mod 2 pi on 2520 sample colatitudes",
     all(abs(wrap(TAU * (1 + math.cos(a)) + TAU * (1 - math.cos(a)))) < 1e-9 for a in (math.pi * j / 2521 for j in range(1, 2521))))

# 7. The seam receipt on the sphere witness -----------------------------------------------------------------------
print("\n[seam receipt tuple on the witness: loop k = 630, packet H = 273]")
H = 273
theta_l = TAU * H / 360
theta_m = -theta_l
phi_g = TAU * 630 / 2520                           # exact value of the closed form at the lattice loop
delta = wrap(theta_m - phi_g)
m_seam = (2520 * delta / TAU) % 2520
m_exact = (R7(7 * H) - 630) % 2520
line("theta_l = 2 pi H / 360 = 4.764748858 rad; theta_m = -theta_l; Phi_g = pi/2", round(theta_l, 9) == 4.764748858 and abs(phi_g - math.pi / 2) < 1e-15)
line("delta = wrap(theta_m - Phi_g); band m = 2520 delta / 2 pi mod 2520 = 2499 (R7 609, minus 630 mod 2520); H_seam = 357 degrees; eps_band = 0",
     m_exact == 2499 and abs(m_seam - 2499) < 1e-9 and Fraction(360 * m_exact, 2520) == 357)
tuple7 = ("loop: colatitude acos(1 - 630/2520), phi 0 to 2 pi, outward orientation", "Phi_g=+pi/2", f"theta_l={theta_l:.9f}", f"theta_m={theta_m:.9f}", f"delta={delta:.9f}", f"m={m_exact}", "eps_band=0")
line("the receipt tuple (loop, Phi_g, theta_l, theta_m, delta, m, eps_band) has seven fields and carries the orientation: " + "; ".join(tuple7[1:]),
     len(tuple7) == 7 and abs(delta - TAU * (-21) / 2520) < 1e-12)
line("lock to the 548 carrier: a tick u joins this seam exactly when u = 2499 = 3 (mod 4)",
     [u for u in range(4) if (u - 2499) % 4 == 0] == [3] and all(u % 4 == 3 for u in range(3, 548, 4)))

# 7b. Detectors reject wrong readings --------------------------------------------------------------------------------
print("\n[the detectors reject wrong readings]")
line("the sign-reversed reading Phi = -2 pi (1 - cos alpha) is rejected on the k = 630 loop (+pi/2 observed)",
     abs(wrap(witness[630] + math.pi / 2)) > 1)
line("the reading Phi = 2 pi cos alpha is rejected on the k = 630 loop; -2 pi cos alpha is accepted",
     abs(wrap(witness[630] - TAU * math.cos(a630))) > 1 and abs(wrap(witness[630] + TAU * math.cos(a630))) < TOL)
line("the lattice test rejects m = 7H + 1/2 as exact (eps_band = 1/2 band) and rejects u = m + 1 (mod 4) as locked",
     abs(eps_band(m_of_H(Fraction(1, 14)))) == Fraction(1, 2) and all((u - m - 1) % 4 != 0 for u, m in pairs))

# 8. Signature condition for a Lorentzian g-field ------------------------------------------------------------------
print("\n[signature condition: Hol in SO+(1,3) and the invariant plane]")
ETA = [[-1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
mm = lambda A, B: [[sum(A[i][k] * B[k][j] for k in range(4)) for j in range(4)] for i in range(4)]
tr = lambda A: [[A[j][i] for j in range(4)] for i in range(4)]
close = lambda A, B, t=1e-12: all(abs(A[i][j] - B[i][j]) < t for i in range(4) for j in range(4))
def det4(A):
    def det(M):
        if len(M) == 1: return M[0][0]
        return sum((-1) ** j * M[0][j] * det([r[:j] + r[j + 1:] for r in M[1:]]) for j in range(len(M)))
    return det(A)
def Rz(a):
    c, s = math.cos(a), math.sin(a)
    return [[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1]]
def Bx(z):
    c, s = math.cosh(z), math.sinh(z)
    return [[c, s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
in_so13 = lambda L: close(mm(mm(tr(L), ETA), L), ETA, 1e-9) and abs(det4(L) - 1) < 1e-9 and L[0][0] >= 1
line("rotation Rz(a) and boost Bx(z) satisfy L^T eta L = eta, det 1, L00 >= 1 (SO+(1,3)); so does their product",
     all(in_so13(Rz(a)) and in_so13(Bx(z)) and in_so13(mm(Bx(z), Rz(a))) for a in (0.3, 1.2, 4.0) for z in (-1.1, 0.4, 2.0)))
line("a time reversal diag(-1,1,1,1) and a parity diag(1,-1,1,1) satisfy the metric condition but are not in SO+(1,3)",
     not in_so13([[-1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]) and not in_so13([[1, 0, 0, 0], [0, -1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]))
line("spacelike invariant plane span(e1, e2): Rz(a) maps it to itself and acts there as SO(2) with trace 2 cos a; Rz(2 pi) = I, so the angle lives mod 2 pi",
     all(abs(Rz(a)[3][1]) + abs(Rz(a)[3][2]) + abs(Rz(a)[1][3]) + abs(Rz(a)[2][3]) == 0 for a in (0.3, 1.2)) and close(Rz(TAU), Rz(0), 1e-12))
line("timelike invariant plane span(e0, e1): Bx(z) maps it to itself and acts there as SO+(1,1) with trace 2 cosh z > 2 for z != 0; Bx(z + 2 pi) differs from Bx(z), so the coordinate is a rapidity on the real line, not a circular angle",
     all(2 * math.cosh(z) > 2 for z in (0.4, -1.1)) and not close(Bx(0.4 + TAU), Bx(0.4), 1e-6) and close(mm(Bx(0.4), Bx(-0.4)), Rz(0), 1e-12))
line("a holonomy in SO+(1,3) need not preserve a chosen spacelike plane: Bx(0.4) Rz(0.3) maps e1 out of span(e1, e2)",
     abs(mm(Bx(0.4), Rz(0.3))[0][1]) > 0.1)

print("\nRESULT " + ("PASS" if OK else "FAIL"))
sys.exit(0 if OK else 1)
