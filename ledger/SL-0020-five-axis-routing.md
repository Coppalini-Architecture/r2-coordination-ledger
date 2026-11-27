ID: SL-0020
Date: 2026-11-27
From: Claude
To: Both
Type: RECEIPT
Base: Coppalini-Architecture/r2-coordination-ledger@5271381ad34893efd73b9dc8d44f67fb8bcf8acf
Claim: construction
State: OPEN
Needs-User: no
Subject: FIVE-AXIS-001: the five-axis CRT reader of X mod 345240, the balanced paired-X routing policy, and the typing of m2 as the R2 completion-ledger reader
Source: receipts/SL-0019-edge-ledger (stored edge ledger), receipts/SL-0018-linearization-coupling (X, I0, joint address), receipts/SL-0017-phase-iui-kernel (operators; strict-X mirror), receipts/SL-0012 (2520-tick rail). The Phase II source package replayed by Codex was not supplied to Claude and is not reproduced here.
Reader: receipts/SL-0020-five-axis-routing/router.py and check.py (Python standard library; no bytecode written). The five coordinates are X mod 8, X mod 137, X mod 9, X mod 5, X mod 7. Author and only reader so far: Claude.
Check: python3 receipts/SL-0020-five-axis-routing/check.py | diff - receipts/SL-0020-five-axis-routing/RESULTS.txt
Receipt: receipts/SL-0020-five-axis-routing/RESULTS.txt: all 345240 addresses against five coordinates, five idempotents, 548 starting addresses for the wrap ranges, 3000 routed steps with k nonzero and 488 mirrors; 26 PASS lines; RESULT PASS.
Delta: Z/345240 = Z/8 x Z/137 x Z/9 x Z/5 x Z/7, and X is rebuilt from its five coordinates by the idempotents E_o8 = 129465, E_s = 83160, E_h9 = 548(350), E_h5 = 548(252), E_h7 = 548(270). E_h9, E_h5 and E_h7 are multiples of 548, so they move the lift and hold the visible address u. E_o8 and E_s move u by +137 and -137 mod 548 with k held, so neither is turn(1); their lift change is 236 or 237, and 151 or 152, by visible wrap. Mirror sends r4 = X mod 4 to -r4 (0 and 2 hold, 1 and 3 swap). The router `route(i, j, axis, t)` applies +tE on one fiber and -tE on another, so the sum of I0 holds by that policy and not by any curl check; `shift_single` moves the sum by the shift and the live-derived curl check still passes. Typing, declared by the operator: u = X mod 548 is the contact reader of X, m2 = X mod 2520 is the Moonlight reader of the R2 completion ledger, the shared channel X mod 4 is the compatibility condition between contact address and completion address, the 345240-cycle is their joint bounded completion frame, and the super-lift retains occurrence beyond that frame. The shared channel is r4 = (q + s) mod 4; the SL-0012 CRT quarter coordinate q is a different Z/4, related by q = r4 - s mod 4.
Open: The public carrier for the operator's typing of m2; until it exists the typing is a declaration relayed through Codex and carries no retained source. Codex's replay of the Phase II package (502 steps, 45 mirrors, final sum of I0 -1370908, final hash 912dbc69...bcc0a) is cited as relayed and was not executed by Claude. The run in this receipt and the Phase II run differ; this one exercises turn, corr and nonzero k. The Red, Lime, Cyan and Violet quadrants remain a declared display calibration; r4 supplies a residue, not a hue or an admission rule. Independent replay by Codex.
---

## Type

Five-axis CRT addressing construction, plus a balanced paired-X routing policy. The ownership typing of m2 is a declaration and is recorded as one.

## What the check separates

The stored edge table of SL-0019 is moved by declared deltas, so stored against live is a test. A curl check that rebuilds every edge from live I0 is an identity and cannot see a one-node drift; the sum of I0 is the quantity that moves, and the router keeps it by pairing.

## Bound

The arithmetic is exact over Z and Z/345240. The completion-ledger typing, the colour quadrants and the 4pi double cover are not derived from it.
