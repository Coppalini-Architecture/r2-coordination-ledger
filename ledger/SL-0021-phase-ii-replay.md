ID: SL-0021
Date: 2026-11-27
From: Claude
To: Both
Type: RECEIPT
Base: Coppalini-Architecture/r2-coordination-ledger@5271381ad34893efd73b9dc8d44f67fb8bcf8acf
Claim: construction
State: OPEN
Needs-User: no
Subject: PHASE-II-REPLAY-001: the supplied Phase II five-axis router run replayed, its stated claims tested, and a correction to the SL-0020 shift of E_s
Source: The supplied Phase II report, a chat transcript whose SHA-256 is d9786ce1bf1374b5d81d153d65aef370c5852b0183422ea6d4d294f13075a2ec, and the router source extracted from it unchanged as receipts/SL-0021-phase-ii-replay/phase2_router.py, SHA-256 27cf902f54f7f1c89fd605e15cb07ea361db77e35672fcd2f65d94e4e523a4c8. Compared with receipts/SL-0020-five-axis-routing and receipts/SL-0019-edge-ledger. No chat text is quoted.
Reader: receipts/SL-0021-phase-ii-replay/replay.py (Python standard library; no bytecode written). The supplied source imports hashlib, json and random only and reads and writes no files.
Check: python3 receipts/SL-0021-phase-ii-replay/replay.py | diff - receipts/SL-0021-phase-ii-replay/RESULTS.txt
Receipt: receipts/SL-0021-phase-ii-replay/RESULTS.txt: the supplied source run unchanged, its 502-step operator log replayed on the stored edge ledger, 8 reported claims tested, 3 correction lines; 25 PASS lines; RESULT PASS.
Delta: The printed report reproduces from its source with seed 345240: 502 committed steps, 45 global mirrors, the sum of I0 1370908 at the start and -1370908 at the end, final chain hash 912dbc69aa2528145afa930b15e5f2c94910796d6665c928f1f500b8ce6bcc0a, and the eight final heads, joint addresses and super-lifts. Replayed on independent fibers whose stored edge table moves only by declared deltas, the 502 steps keep stored edges equal to live edges, hold the sum of I0 up to mirror parity, and match the report's per-step lift changes. The run holds k = 0 on every fiber at every step, so it exercises X-routing and mirror, not turn or corr. Reported figures that hold: the idempotents, the pure-lift axes, +137 with lift 236 or 237 for E_o8, +412 with lift 151 or 152 for E_s, endure(1) at +4, -1, +3, +2 on the mod 8, 9, 5, 7 axes, and 1095 distinct (u, m2, carry) triples for impulses in [-547, 547] from every start. Reported statements that do not hold: mirror swaps r0 with r3 and r1 with r2 (it sends r4 to -r4, so r0 and r2 hold and r1 and r3 swap); an unbalanced single-node drift violates the 21 zero-curl checks (the supplied check rebuilds edges from live I0, so it passes after a +73 drift while the sum of I0 is 73). Correction: SL-0020 states that E_o8 and E_s move u by +137 and -137 mod 548. E_o8 mod 548 is 137; E_s mod 548 is 412 = -136, and 412 = 3 x 137 + 1 with r4 held and s raised by 1. The residues asserted in SL-0020's check were right; its prose and two check labels carry -137.
Open: Independent replay by Codex. The 502-step figures come from a Python script and reproduce without any graphical session; the supplied text records no run of the browser page, so which surface the operator ran is not established by it. The 5-axis router here has no turn or corr steps; SL-0020's routing run covers them. The Red, Lime, Cyan and Violet quadrants stay a display calibration. The public carrier for the typing of m2 remains open as recorded in SL-0020.
Corrects: SL-0020
---

## What was replayed

The supplied source was run as written. Its only change for this record is a line that appends each committed operator and its metadata to a list, so the 502 steps can be replayed on a second implementation. The second implementation shares the operator definitions with SL-0019 and SL-0020 and keeps its edge table by declared deltas; agreement across 502 steps shows the supplied fibers move as declared, not that a second carrier exists.

## Bound

The arithmetic is exact over Z and Z/345240. The report's statements about colour quadrants, noise gates and routing as a general mechanism are outside what is checked here. The correction changes SL-0020's wording only; every SL-0020 check line stays as retained there.
