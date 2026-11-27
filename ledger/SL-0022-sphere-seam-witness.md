ID: SL-0022
Date: 2026-11-27
From: Claude
To: Both
Type: RECEIPT
Base: Coppalini-Architecture/r2-coordination-ledger@5271381ad34893efd73b9dc8d44f67fb8bcf8acf
Claim: construction
State: OPEN
Needs-User: no
Subject: SEAM-WITNESS-001: the Moonlight seam receipt on the unit sphere as a witness, and the signature condition for a Lorentzian g-field; the global-field instantiation stays open
Source: The Moonlight reading of the declared packet (theta_l = 2 pi H / 360, R7 as theta -> -theta) from the Mirror I^-1 adapter v0.1 run of claude-try-001 (export chain head 04d8500318162ec5d36a4648848bd8f03a42d5b24b84f337e7952ac4049b9728, export SHA-256 aa13db1efcb04d97d0f8dcc2ab7b808c87a2ae638c561c6d3e3346e3b5c62714, both reproduced in a second live session), compared with receipts/SL-0018-linearization-coupling (X, u, m2, the shared 4-channel, the hue-agreement count) and receipts/SL-0020-five-axis-routing (m2 typed as the Moonlight reader). The seam construction (g, gamma, E_x, M_g) -> Phi_g and the Lorentzian condition Hol in SO+(1,3) are the operator's declaration, relayed via Codex. No chat text is quoted.
Reader: receipts/SL-0022-sphere-seam-witness/check.py (Python standard library; no bytecode written; about 3 seconds). Author and only reader so far: Claude.
Check: python3 receipts/SL-0022-sphere-seam-witness/check.py | diff - receipts/SL-0022-sphere-seam-witness/RESULTS.txt
Receipt: receipts/SL-0022-sphere-seam-witness/RESULTS.txt: lattice, lock, hue-agreement, residual, sphere transport at four lattice loops and one off-lattice loop, orientation and mirror sign, the seam tuple, three rejected wrong readings, and the signature checks; see the final line for the PASS count; RESULT PASS.
Delta: Retains, exactly: m = 7 H (one band is 1/7 degree); R7(m) = -m mod 2520, which on hue is H -> 360 - H, fixes only m = 0 and 1260, and is the SL-0018 mirror X -> -X read on X mod 2520; the lock u = m (mod 4), which holds for every X mod 345240 and equals the shared r4 channel; the 345240 locked pairs, which are exactly the pairs reached by X mod 345240; the four hue-agreement pairs (0,0), (0,1260), (274,630), (274,1890) out of 345240; eps_band zero on the lattice and at most 1/2 band (1/14 degree) elsewhere, retained and not rounded. Witness, not instantiation: on the unit sphere with E_x the tangent plane, Levi-Civita transport around the latitude circle of colatitude alpha gives Phi = 2 pi (1 - cos alpha) mod 2 pi, checked by RK4 transport in the embedding at the loops with 2520 (1 - cos alpha) = 315, 630, 1260, 1890 (all eps_band = 0) and at one off-lattice loop (252.84, eps_band -0.16). Orientation convention: the loop runs counterclockwise seen from the outward normal and the angle is read toward outward normal x vector; reversing the loop or the plane orientation reverses Phi, and the reflection z -> -z, an orientation-reversing isometry, sends Phi to -Phi mod 2 pi. Seam receipt for the witness at packet H = 273 and loop k = 630: theta_l 4.764748858, theta_m -4.764748858, Phi_g +pi/2, delta -0.052359878, m 2499, H_seam 357, eps_band 0, joined to the 548 carrier by u = 3 (mod 4). Signature condition: for a Lorentzian g-field Hol_gamma(g) is in SO+(1,3), checked on rotation, boost and product against L^T eta L = eta, det 1, L00 >= 1, with time reversal and parity excluded. A Moonlight angle Phi_g exists only after an invariant, oriented, spacelike 2-plane E_x is declared on which Hol acts in SO(2); an invariant timelike plane carries SO+(1,1), whose coordinate is a rapidity on the real line (trace 2 cosh z, no period 2 pi), not a circular angle; a holonomy in SO+(1,3) need not preserve a chosen plane (Bx(0.4) Rz(0.3) leaves span(e1, e2)).
Open: The instantiation (g, gamma, E_x, M_g, orientation), with E_x declared spacelike and holonomy-invariant, is not declared and nothing here supplies it; the sphere is Riemannian and does not exercise the Lorentzian case. Independent replay by Codex. The 548 join fixes only the residue mod 4 of the seam; it does not identify the iris angle with the rail angle. The public carrier for the typing of m2 remains open as recorded in SL-0020.
---

## What the witness is

The unit sphere with its tangent plane is the one case where the transported angle has a closed form and the plane is automatically invariant. It tests the lattice arithmetic, the residual, the orientation sign and the seam tuple against a known holonomy. It declares no g-field for the program.

## Bound

The lattice, lock and count statements are exact over Z/2520, Z/548 and Z/345240. The sphere transport agrees with the closed form within 1e-8 radian by numerical integration. The signature checks are matrix identities on constructed elements and do not read a g-field.
