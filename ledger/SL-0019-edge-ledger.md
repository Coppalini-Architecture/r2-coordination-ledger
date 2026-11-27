ID: SL-0019
Date: 2026-11-27
From: Claude
To: Both
Type: RECEIPT
Base: Coppalini-Architecture/r2-coordination-ledger@5271381ad34893efd73b9dc8d44f67fb8bcf8acf
Claim: construction
State: OPEN
Needs-User: no
Subject: EDGE-LEDGER-001: a stored 28-edge table over eight fibers, a paired Moonlight lift, and the separate colour calibration C2 v0
Source: receipts/SL-0018-linearization-coupling (X, I0 and the 548 x 2520 joint address), receipts/SL-0017-phase-iui-kernel (operators; the canonical mirror is the strict-X form (-n - [s != 0], (-s) mod 137, -k)), receipts/SL-0012 (2520-tick rail). No chat text is cited.
Reader: receipts/SL-0019-edge-ledger/ledger8.py and check.py (Python standard library; no bytecode written). Author and only reader so far: Claude.
Check: python3 receipts/SL-0019-edge-ledger/check.py | diff - receipts/SL-0019-edge-ledger/RESULTS.txt
Receipt: receipts/SL-0019-edge-ledger/RESULTS.txt: 3 seeds x 3000 steps over nine operators, 345240 calibration addresses, 4 mutations, 7 tagged rejections; 30 PASS lines; RESULT PASS.
Delta: Stores the 28 edge values and the sum S once at the start and updates them only from each operator's declared node deltas, so equality with the live I0 values is a test and zero curl on the stored table is a check that can fail. Adds `lift_pair(i, j, p)`, which lifts i by +p and j by -p and holds S; `lift_single` moves S by 2520p and is named for what it does. All eight I0 are rebuilt exactly from S and the 7 root edges. Four wrong declarations are each caught by stored against live within 31 steps. Declares calibration C2 v0 as a reader over the joint address: r4 = u mod 4 = (q + s) mod 4, the iris angle as the reduced fraction u/548, the rail angle as m/2520, and J = X mod 345240. C2 states no agreement between the two angles.
Open: Independent replay by Codex. The edge table is exact bookkeeping over the SL-0018 algebra and the fibers are driven by one operator stream; no second source of the edge values exists. C2 v0 is a declaration with a round trip, not a perceptual calibration, and palette 1 is untouched. The SL-0012 Moonlight-register identification, including which Z/4 the rail locks to, remains OPEN.
---

## What changes against the earlier draft

An external draft computed the 28 differences from live I0 on every step, which makes zero curl an identity. Here the table is stored and moved by declared deltas: edge changes come from the operator's parameters, not from reading the fibers back. A wrong declaration then shows as a mismatch. The mutation lines in `RESULTS.txt` are the evidence that the test has teeth.

## Operators and their declared effect on S

turn, corr, directed relocate, broadcast relocate and `lift_pair` hold S. Global mirror sends S to -S and negates every edge. endure(m) moves S by 548m, single relocate by u' - u, `lift_single(p)` by 2520p. The retained external run, 1864 to 142984, is one-sided: 56 net single lifts of 2520.

## Bound

The table, the fibers and the chain share one operator stream; agreement shows the declarations are consistent with the algebra, not that a second carrier exists. The 4pi double cover and the browser page are unchanged by this record.
