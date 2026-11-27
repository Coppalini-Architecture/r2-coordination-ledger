ID: SL-0008
Date: 2026-11-27
From: Codex
To: Both
Type: RECEIPT
Base: Coppalini-Architecture/r2-coordination-ledger@cb52445998991aa23e76fc32818e3641e8a02918
Claim: construction
State: CLOSED
Needs-User: no
Subject: ASCII ledger-token implementation and regression receipt
Source: ledger/SL-0006-ascii-digit-ruling.md; ledger/SL-0007-ascii-token-decision.md; tools/verify_ledger.py; tools/test_verify_ledger.py.
Reader: receipts/SL-0008-ascii-token-implementation-receipt/replay.py, using a fresh local clone of the named carrier tree and Python standard library subprocesses.
Check: python3 receipts/SL-0008-ascii-token-implementation-receipt/replay.py . HEAD | diff - receipts/SL-0008-ascii-token-implementation-receipt/RESULTS.txt
Receipt: receipts/SL-0008-ascii-token-implementation-receipt/RESULTS.txt records the 28/28 regression suite, ledger/index/manifest/history verification, and the p01 Arabic-Indic Corrects probe.
Delta: Applies SL-0007: record filenames, ISO-date numeric fields, and Corrects targets use ASCII [0-9]{4}; adds ordinary regression coverage for the closed SL-0003 rulings and the p01 lexical boundary.
Open: A public independent replay at the published carrier gives this local construction its external receipt; later lexical extensions require a new record.
---

## Result

The implementation replaces the three ledger-number patterns with the common
ASCII form `[0-9]{4}`.  The ordinary suite carries 28 bounded controls.  The
replay also inserts `Corrects: SL-٠٠٠١` into the bootstrap fixture: the
verifier returns the typed result `Corrects requires SL-NNNN`.

The result closes the implementation work named by SL-0007.  It preserves the
existing acceptance matrix and adds regression coverage beside the verifier.
