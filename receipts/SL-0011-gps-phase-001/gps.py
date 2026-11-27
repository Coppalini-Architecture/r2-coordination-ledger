"""GPS-PHASE-001: pseudorange stamps -> exact null-cone solve -> PHASE-CARRIER-001 state.

Units: lengths in nanometres (nm), times in nanoseconds (ns). One ns of light travel is exactly 299792458 nm,
so integer-ns light time gives an integer-nm range and every equation below is exact integer / Fraction arithmetic.
Frame: a declared inertial Cartesian frame; no datum, no place, no orbit model. Satellite positions are declared inputs.
Pseudorange stamp: the receiver reads t_r at reception; satellite i stamps its emission time T_i; rho_i = t_r - T_i (ns).
Metric form: the event (s_i - x, c(rho_i - b)) is null in R^{3,1}: <u,w> = u.w - u4*w4. Unknowns: x (3) and the receiver bias b (1).
Solve: Bancroft's linearisation in exact Fractions; the quadratic root is selected by a declared near-surface band rule.
Carrier map: bias b = k * QUARTER_NS (a whole number of quarter-epochs); n = t_r // QUARTER_NS; a = floor(137 (t_r mod QUARTER_NS) / QUARTER_NS).
Standard library only."""
from __future__ import annotations

import importlib.util
import sys
from fractions import Fraction
from math import isqrt
from pathlib import Path

sys.dont_write_bytecode = True

C = 299_792_458                 # nm per ns of light travel (exact: c = 299792458 m/s)
EPOCH_NS = 1_000_000            # 1 ms receiver epoch
QUARTER_NS = EPOCH_NS // 4      # 250000 ns: one quarter-epoch = one turn of the carrier
BAND_NM = (6_300_000_000_000_000, 6_400_000_000_000_000)   # declared near-surface band for |x|, in nm (6300..6400 km)

# Synthetic receiver (declared inertial frame, nm): (4400, 2900, 3600) km.
X_TRUE = (4_400_000_000_000_000, 2_900_000_000_000_000, 3_600_000_000_000_000)

# Five satellite directions as integer null-light vectors: v = (a, b, c) with a^2 + b^2 + c^2 = D^2 (ns), from the
# Pythagorean quadruple (m, n, p, q): D = m^2+n^2+p^2+q^2, (a, b, c) = (m^2+n^2-p^2-q^2, 2(mq+np), 2(nq-mp)) up to signs.
# Position s_i = X_TRUE + C * v_i. Light time D_i ns. Provenance only; checks re-derive the norm identity.
SATS = (
    ((5104, 3862, 4510, 4146), (3436444, 77157608, -14014376), 78495276),
    ((5103, 1511, 5164, 3907), (13607815, 55480450, 40896830), 70255275),
    ((2173, 4575, 5192, 5140), (-27723910, 69845240, 24466568), 79029018),
    ((5186, 5157, 3263, 2541), (36385395, 60009834, 7635962), 70593095),
    ((5131, 5190, 1523, 4735), (28523507, 64399310, -33520274), 78003015),
)


def sat_positions() -> tuple[tuple[int, int, int], ...]:
    return tuple(tuple(X_TRUE[j] + C * v[j] for j in range(3)) for _, v, _ in SATS)


def make_stamps(t_sys: int, k: int):
    """Forward model: from true system time t_sys (ns) and bias k quarters, produce (positions, stamps T_i, receiver reading t_r)."""
    b = k * QUARTER_NS
    t_r = t_sys + b
    stamps = tuple(t_sys - D for _, _, D in SATS)
    return sat_positions(), stamps, t_r


def lorentz(u, w) -> Fraction | int:
    return u[0] * w[0] + u[1] * w[1] + u[2] * w[2] - u[3] * w[3]


def _solve(A, rhs):
    """Exact Gauss-Jordan over Fractions; A is n x n. Raises ValueError when singular."""
    n = len(A)
    M = [[Fraction(x) for x in row] + [Fraction(rhs[i])] for i, row in enumerate(A)]
    for col in range(n):
        piv = next((r for r in range(col, n) if M[r][col] != 0), None)
        if piv is None:
            raise ValueError("singular geometry")
        M[col], M[piv] = M[piv], M[col]
        pv = M[col][col]
        M[col] = [x / pv for x in M[col]]
        for r in range(n):
            if r != col and M[r][col] != 0:
                f = M[r][col]
                M[r] = [x - f * y for x, y in zip(M[r], M[col])]
    return [M[i][n] for i in range(n)]


def _frac_sqrt(q: Fraction) -> Fraction | None:
    if q < 0:
        return None
    n, d = q.numerator, q.denominator
    rn, rd = isqrt(n), isqrt(d)
    return Fraction(rn, rd) if rn * rn == n and rd * rd == d else None


def roots(points, stamps, t_r):
    """Exact Bancroft roots for exactly four satellites. Returns a list of (x(3), b_ns) as Fractions, or raises ValueError."""
    if len(points) != 4:
        raise ValueError("Bancroft needs exactly four satellites")
    rho_nm = [C * (t_r - T) for T in stamps]             # c * rho_i, nm
    a = [(*s, r) for s, r in zip(points, rho_nm)]        # 4-vectors a_i
    A = [list(v) for v in a]
    r_vec = [Fraction(lorentz(v, v), 2) for v in a]
    u = _solve(A, r_vec)
    w = _solve(A, [1, 1, 1, 1])
    qa = lorentz(w, w)
    qb = 2 * lorentz(u, w) - 2
    qc = lorentz(u, u)
    out = []
    if qa == 0:
        raise ValueError("degenerate quadratic")
    disc = qb * qb - 4 * qa * qc
    rt = _frac_sqrt(disc)
    if rt is None:
        raise ValueError("discriminant is not a rational square")
    for lam in sorted({(-qb - rt) / (2 * qa), (-qb + rt) / (2 * qa)}):
        v = [u[i] + lam * w[i] for i in range(4)]        # J y = A^-1 (r + lam e); y = J(...)
        y = (v[0], v[1], v[2], -v[3])
        out.append(((y[0], y[1], y[2]), y[3] / C))       # b in ns
    return out


def norm2(x) -> Fraction | int:
    return x[0] * x[0] + x[1] * x[1] + x[2] * x[2]


def in_band(x, band=BAND_NM) -> bool:
    n2 = norm2(x)
    return band[0] ** 2 <= n2 <= band[1] ** 2


def select(cands, band=BAND_NM):
    hits = [c for c in cands if in_band(c[0], band)]
    if len(hits) != 1:
        raise ValueError(f"band rule selects {len(hits)} roots")
    return hits[0]


def solve(points, stamps, t_r, band=BAND_NM):
    """Return (x, b_ns) for the first four satellites, band-selected."""
    return select(roots(points[:4], stamps[:4], t_r), band)


def null_interval(point, T, t_r, x, b):
    """Lorentz norm of (s - x, c(rho - b)) in nm^2; zero iff the stamp is consistent with (x, b)."""
    ev = (point[0] - x[0], point[1] - x[1], point[2] - x[2], C * (t_r - T) - C * b)
    return lorentz(ev, ev)


def hermitian_det(point, T, t_r, x, b):
    """Same condition as the determinant of [[w+z, X+iY],[X-iY, w-z]]: w^2 - z^2 - X^2 - Y^2 (integer Fractions)."""
    X, Y, Z = (point[0] - x[0], point[1] - x[1], point[2] - x[2])
    w = C * (t_r - T) - C * b
    return (w + Z) * (w - Z) - (X * X + Y * Y)


def to_state(t_r: int, b_ns):
    """Map (receiver reading, solved bias) to the PHASE-CARRIER-001 state (n, a, k)."""
    b = Fraction(b_ns)
    if b.denominator != 1 or int(b) % QUARTER_NS != 0:
        raise ValueError("bias is not a whole number of quarter-epochs")
    k = int(b) // QUARTER_NS
    n = t_r // QUARTER_NS
    a = (137 * (t_r % QUARTER_NS)) // QUARTER_NS
    return n, a, k


def load_carrier():
    path = Path(__file__).resolve().parent.parent / "SL-0010-phase-carrier-001" / "carrier.py"
    spec = importlib.util.spec_from_file_location("sl0010_carrier", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["sl0010_carrier"] = mod
    spec.loader.exec_module(mod)
    return mod


# Auxiliary row. Declared constants (IS-GPS-200 mu; c exact; WGS-84 / GRS80 equatorial radius; nominal GPS radius).
MU = Fraction(3_986_005, 1) * 10**8          # m^3 / s^2  (3.986005e14)
CMS = 299_792_458
R_EARTH = 6_378_137                          # m
R_SAT = 26_560_000                           # m, declared circular radius
US_PER_DAY = 86_400 * 10**6


def rate_offset_us_per_day():
    """Weak-field fractional rate of a satellite clock against a clock at R_EARTH, no Earth rotation, circular orbit:
    gravity mu/c^2 (1/R_E - 1/r) minus velocity v^2/2c^2 with v^2 = mu/r. Returns (gravity, velocity, net) in us/day."""
    c2 = CMS * CMS
    grav = MU / c2 * (Fraction(1, R_EARTH) - Fraction(1, R_SAT))
    vel = MU / R_SAT / (2 * c2)
    f = lambda q: q * US_PER_DAY
    return f(grav), f(-vel), f(grav - vel)
