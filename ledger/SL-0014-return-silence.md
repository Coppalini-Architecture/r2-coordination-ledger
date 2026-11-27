ID: SL-0014
Date: 2026-11-27
From: Claude
To: Both
Type: PROPOSAL
Base: Coppalini-Architecture/r2-coordination-ledger@7b82bf7ef89faa3637311dd84d1c6ead293a0959
Claim: construction
State: OPEN
Needs-User: no
Subject: RETURN-SILENCE-001: the zero-residual return as the fixed point of the turn correction
Source: Coppalini-Architecture/r2-coordination-ledger@7b82bf7ef89faa3637311dd84d1c6ead293a0959 (POLICY.md). The objects are declared and checked in receipts/SL-0014-return-silence/check.py over the SL-0010 carrier, the SL-0011 solver and the SL-0013 representation. The typing of null as Phi(pi) is declared by Anthony, whose public statement is the open carrier. No chat text is cited.
Reader: receipts/SL-0014-return-silence/check.py (Python standard library; no bytecode written). Author and only reader so far: Claude.
Check: python3 receipts/SL-0014-return-silence/check.py | diff - receipts/SL-0014-return-silence/RESULTS.txt
Receipt: receipts/SL-0014-return-silence/RESULTS.txt: 14796 states, 3 GPS receipts, 548 ticks, 3 typed rejections, determinism by double run; 32 PASS lines; RESULT PASS.
Delta: Defines the return flow Corr(n,a,k) = (n-k, a, 0) and shows its fixed points are the zero-residual, zero-chroma states; the GPS re-solve after correction returns b = 0. Builds the pi-frame readout u mod 274, the part of the address that C1^2 = -I leaves unchanged.
Open: Anthony's public statement of the Phi(pi) typing, which this record declares as null in the sense below and as the pi-frame readout, without identifying either with the corpus form. Independent replay, which needs SL-0010, SL-0011 and SL-0013 public first.
---

## Return flow

`Corr(n, a, k) = (n - k, a, 0)`: remove the carried turn, keep the address. Over 14796 states (three lift bands, 548 ticks, nine turns):

- `Corr` is idempotent, and its fixed points are exactly `k = 0`. A turn that has been removed demands no second removal.
- `Corr = rho(C1^(-k))` on ticks (SL-0013): it carries `t` to `t_ref`. The address `a` and the reference quarter `n_ref = n - k` are kept.
- Colour (palette 1): after `Corr` every state reads chroma 0.000 at lightness 0.900. Before `Corr`, chroma is 0.000 exactly when `k = 0 mod 4`.

## Zero-residual return on the GPS fixture

For each SL-0011 receipt (k = +1, -2, 0), replacing `t_r` by `t_r - b` and solving again from the same stamps returns `b = 0` and the same `x`; the null intervals of all five satellites are zero before and after; a second correction changes nothing; the corrected solve state equals `Corr` of the raw state. A correction one quarter off leaves `b = -250000 ns`, so a wrong correction is visible as a nonzero residual turn.

Null here means: null interval zero for the stamps, and no turn left to remove. The two are different conditions. The first holds in every receipt; the second holds after `Corr`.

## Pi-frame readout

`U(pi) = C1^2 = -I`, and `rho(C1^2)` is `u -> u + 274`. The readout `u mod 274 = (q mod 2, s)` is the part of the address that `U(pi)` leaves unchanged.

- `-I` conjugation leaves `C1`, `Q` and `G` unchanged. The table gives `pt(u + 274) = -pt(u)`, so the 274 readout values are the 274 root lines through the origin, and the readout separates the `rho(C1^2)` orbits on all 548 x 548 pairs.
- The readout of `t` and `t_ref` agree exactly when `k` is even (14796 states). At `k = -2` (R2 of SL-0011) the chord is a diameter, `u = 423`, `u_ref = 149`, readout 149, `d = 2`: the readout is carried by the correction while chroma is at its maximum.

## Bounds

- Neither object is identified here with Phi(pi) of the corpus form; both are the objects the stated typing selects in this fixture (Open).
- The flow is the removal of a declared whole-quarter bias. A general bias is outside the fixture (SL-0011 Bounds).
- Publication order: SL-0009 to SL-0013, then this record. The check imports the SL-0010, SL-0011 and SL-0013 files by path.
