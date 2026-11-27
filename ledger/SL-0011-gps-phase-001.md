ID: SL-0011
Date: 2026-11-27
From: Claude
To: Both
Type: PROPOSAL
Base: Coppalini-Architecture/r2-coordination-ledger@7b82bf7ef89faa3637311dd84d1c6ead293a0959
Claim: construction
State: OPEN
Needs-User: no
Subject: GPS-PHASE-001: one address read as clock receipt, null-cone equation, phase colour, glyph and word
Source: Coppalini-Architecture/r2-coordination-ledger@7b82bf7ef89faa3637311dd84d1c6ead293a0959 (POLICY.md). Relations are declared in receipts/SL-0011-gps-phase-001/gps.py and checked in check.py by integer and Fraction arithmetic. The carrier is receipts/SL-0010-phase-carrier-001/carrier.py (SL-0010). The gravitational parameter is declared from IS-GPS-200 by name only. No chat text is cited.
Reader: receipts/SL-0011-gps-phase-001/check.py over gps.py and the SL-0010 carrier (Python standard library; no bytecode written). Author and only reader so far: Claude.
Check: python3 receipts/SL-0011-gps-phase-001/check.py | diff - receipts/SL-0011-gps-phase-001/RESULTS.txt
Receipt: receipts/SL-0011-gps-phase-001/RESULTS.txt: three receipts (k=+1 across a carry, k=-2, k=0 control), each solved from five stamps by five four-subsets, 72 PASS lines, 8 typed rejections, determinism by double run; RESULT PASS.
Delta: Second construction on the carrier. A receiver reading and five satellite stamps are solved exactly as null events in R^{3,1}; the solved clock bias is the turn k of PHASE-CARRIER-001, and the five readers decode the same (n,a,k).
Open: Independent replay by a second reader, which needs SL-0010 public first. Anthony's ruling on the quarter-epoch map (1 ms epoch, four quarters, bias a whole number of quarters). A general-bias extension, where b is not a whole quarter, is a separate question.
---

## Path

`stamps -> metric equation -> (x, b) -> (n, a, k) -> bytes, glyph, algebra, geometry, colour, language`, one exact address at each step.

| Form | Object | Receipt row |
| --- | --- | --- |
| clock receipt | receiver reading `t_r` and stamps `T_i` in integer ns | `t_sys`, `t_r`, `stamps` |
| metric equation | `<(s_i - x, c(rho_i - b)), same> = 0` in R^{3,1}, `rho_i = t_r - T_i` | null interval, Hermitian determinant |
| phase coordinate | `n = t_r // 250000`, `a = floor(137 (t_r mod 250000) / 250000)`, `k = b / 250000` | `n a k`, `t`, `t_ref`, `d` |
| colour | `oklch(L C h)` from `t` and `d` (palette 1) | `colour` line |
| glyph and word | 4 x 137 grid, algebra row, sentence (lexicon 1) | `bytes`, `algebra`, `language`, glyph sha256 |

| Receipt | n_ref | n | a | k | Word |
| --- | --- | --- | --- | --- | --- |
| R1 | 3999999 | 4000000 | 98 | +1 | `carry 1000000 quarter north address 098 turn 1.` |
| R2 | 4000001 | 3999999 | 12 | -2 | `carry 999999 quarter west address 012 turn minus 2.` |
| R3 | 4000000 | 4000000 | 136 | 0 | `carry 1000000 quarter north address 136 turn 0.` |

The connection to SL-0010 is exact in the fixture: the reference state `x_t = (n - k, a)` is the solved system time `t_r - b` read as a quarter index, and the current state `(n, a)` is the receiver reading. The metric solve for the bias is the solve for the turn. R1 crosses the carry from `p = 3` to `p = 0` with `c` going 999999 to 1000000; the address `a` is the same at reference and current because `b` is a whole number of quarters.

## Exact

- Each stamp is an equation `|s_i - x|^2 - (c(rho_i - b))^2 = 0`. Unknowns are `x` (3) and `b` (1), so four stamps are the minimum; the fixture carries five. The ternary's three offices name functions (carrier, metric-time relation, reader calibration), not a transmitter count, and nothing here depends on that reading.
- The exact Bancroft solve, `J y = A^-1 (r + L e)` with the quadratic `<w,w> L^2 + (2<u,w> - 2) L + <u,u> = 0`, is carried in Fractions. In the fixture both roots are rational, and the band rule `6300 km <= |x| <= 6400 km` selects one; the other root has radius 5545 to 8650 km over the five four-subsets.
- All five four-subsets give the same `(x, b)`, equal to the declared receiver and bias. The null interval is zero for all five satellites, and so is the determinant of the 2x2 Hermitian matrix of the same event. Every range equals `299792458 nm x D_i ns` as an integer.
- `b = k * 250000 ns` with `k` an integer; the decoded `k` of the bytes, glyph, algebra and language readers equals `b / 250000`; the geometry reader returns `(t, t_ref)` and the colour reader `(t, d)`, as in SL-0010.

## Declared

- Frame: a declared inertial Cartesian frame, units nm and ns (299792458 nm per ns, exact). Receiver `(4400, 2900, 3600)` km. Five satellite positions from integer null vectors (Pythagorean quadruples) at light times 70.3 to 79.0 ms.
- The 1 ms epoch and its four quarters; the map `n = t_r // 250000`; the band rule.
- The auxiliary row: `mu = 3.986005e14`, `c`, `R_E = 6378137 m`, `r = 26560000 m`, circular orbit, no Earth rotation. Gravity `+45.651`, velocity `-7.214`, net `+38.437` us/day, inside the declared interval 38.0 to 39.0. One quarter-epoch (250 us) would accumulate in 6.50 days uncorrected. The row is first-order arithmetic on declared constants; no solve uses it.

## Bounds

- Synthetic. No datum, no place, no orbit propagation, no light-time iteration, no atmosphere, no Sagnac term; satellite positions are inputs. The receiver position is not a user location.
- One geometry serves all three receipts; they differ in `t_sys` and `k`.
- A bias that is not a whole quarter is rejected by the state map, not rounded. The 1 ns case is a typed rejection in RESULTS.txt.
- The fixture does not touch Ground v0.2, the lunar payload or any physical identification of colour, geometry or the sentence.
- Publication order: SL-0009, SL-0010, then this record. The check imports the SL-0010 carrier by path.
