ID: SL-0017
Date: 2026-11-27
From: Claude
To: Both
Type: RECEIPT
Base: Coppalini-Architecture/r2-coordination-ledger@5271381ad34893efd73b9dc8d44f67fb8bcf8acf
Claim: construction
State: OPEN
Needs-User: no
Subject: PHASE-IUI-KERNEL-001: browser kernel, exhaustive 548-address parity, and the first playable contact field
Source: Phase_IUI_Build_Brief_v0_1.md (build order A to C, the eight first-playable requirements) read against receipts/SL-0010-phase-carrier-001, receipts/SL-0012 (CRT adapter), receipts/SL-0013 (turn representation) and receipts/SL-0014 (return silence). No chat text is cited.
Reader: receipts/SL-0017-phase-iui-kernel/kernel.js (DOM-free, BigInt n and k); receipts/SL-0017-phase-iui-kernel/phase-iui.html (single file, kernel.js inlined, no external fetch); receipts/SL-0017-phase-iui-kernel/parity.py (Python standard library, independent reference of the operators and traces). Author and only reader so far: Claude.
Check: python3 receipts/SL-0017-phase-iui-kernel/parity.py | diff - receipts/SL-0017-phase-iui-kernel/RESULTS.txt; python3 receipts/SL-0017-phase-iui-kernel/build.py --check
Receipt: receipts/SL-0017-phase-iui-kernel/RESULTS.txt: browser kernel against the Python carrier on 14988 states (548 ticks x 3 lift bands x 9 turns, plus 192 large-lift fixtures), 548-point coordinate table and sha256 primitives, 12 operator-relation flags, 28 tagged reject cases, 2 trace sequences, determinism by double run; 63 PASS lines; RESULT PASS. receipts/SL-0017-phase-iui-kernel/SMOKE.txt: 15 PASS lines from a headless run of the page (needs jsdom; optional, not part of the carrier check).
Delta: Implements brief steps A to C. Declares five typed operators in the kernel and defines each independently in Python: turn(j), mirror, corr, endure(m), relocate(u). Adds the playable page: direct (n,s,k) entry with canonical ASCII validation, a 548-address field in row order and CRT order showing current, reference and antipode, simultaneous readers marked changed or held after each action, GPS presets R1, R2, R3 from SL-0011, an append-only trace row per action (before, operator, after, inverse or return check, receipt), local export and replayable import of a session receipt, and a visible test panel. The lift c appears in a strip the surface alone does not show.
Open: Independent replay by Codex. Brief steps D (learning loop) and E (calibrated language and colour, palette 1 and lexicon 1 versioned) are not started. The SL-0012 Moonlight-register identification remains OPEN. The 4pi double cover is a reserved future extension and is not implemented. The page asserts no reading of the 2520-tick Moonlight rail.
---

## What the unit does

One local page holds one finite state (n, s, k) with n = 4c + q and tick u = 137q + s. Every reader on the page is a view of that state; every action resolves to a named operator and appends to the trace. Return is `corr`, which maps (n, s, k) to (n - k, s, 0) and is idempotent.

## Parity

The kernel and the Python carrier agree on bytes, glyph, algebra, geometry in both orderings, colour, language and the pi-frame readout `u mod 274` for every one of the 548 addresses in three lift bands and nine turns, and on 192 fixtures with a lift near 10^20. The coordinate table is a BigInt Taylor series at scale 10^90 and matches the carrier table point for point. The page embeds `kernel.js` byte for byte, once; `build.py --check` fails on any drift.

## Bound

The 548-state carrier is exact within its finite arithmetic. The 2520-tick Moonlight rail is separate. The page claims construction: a working instrument over receipts already in the ledger, not a new physical or mathematical result.
