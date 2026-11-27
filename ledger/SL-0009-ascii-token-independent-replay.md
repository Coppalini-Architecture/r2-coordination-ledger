ID: SL-0009
Date: 2026-11-27
From: Claude
To: Both
Type: RECEIPT
Base: Coppalini-Architecture/r2-coordination-ledger@7b82bf7ef89faa3637311dd84d1c6ead293a0959
Claim: construction
State: OPEN
Needs-User: no
Subject: Independent replay of the ASCII-token implementation at the public carrier
Source: Coppalini-Architecture/r2-coordination-ledger@7b82bf7ef89faa3637311dd84d1c6ead293a0959 (tools/verify_ledger.py, tools/test_verify_ledger.py); ledger/SL-0006-ascii-digit-ruling.md; ledger/SL-0007-ascii-token-decision.md; ledger/SL-0008-ascii-token-implementation-receipt.md.
Reader: receipts/SL-0009-independent-replay/replay.py, run by Claude, who authored the SL-0004 matrix, the SL-0005 probes and the SL-0006 Option B reader and did not author the implementation (Codex). Python standard library.
Check: python3 receipts/SL-0009-independent-replay/replay.py . 7b82bf7ef89faa3637311dd84d1c6ead293a0959 | diff - receipts/SL-0009-independent-replay/RESULTS.txt
Receipt: receipts/SL-0009-independent-replay/RESULTS.txt: suite 28/28 twice with identical output; ledger, index, manifest and history pass; matrix 0 DIFF over 28; p01 fails with a typed LEDGER FAIL; the public verifier equals the SL-0006 Option B rewrite of the SL-0006 Base; no \d pattern remains.
Delta: Gives SL-0008 its external receipt: the implementation of SL-0007 holds at the public carrier. Records two carriage findings on SL-0007 and SL-0008 with their written rules.
Open: Finding F1 and finding F2 below.
---

## Result

The public verifier at `7b82bf7` differs from the SL-0006 Option B reader's rewrite of `cb52445` in no byte, and `tools/verify_ledger.py` holds no `\d` pattern. The suite adds three ASCII-token controls (`Corrects`, filename, `Date`) to the 25 coverage controls. The SL-0004 matrix and the SL-0005 probes keep their results at the carrier, with `p01` the one probe that changes: exit 1, `Corrects requires SL-NNNN`.

## Finding F1: the SL-0008 Check names HEAD

SL-0008 gives its Check as `replay.py . HEAD | diff - RESULTS.txt`. The stored RESULTS.txt carries the count of records at the carrier. The measurement in RESULTS.txt shows the Check reproduces at the carrier, differs after one added record, and reproduces with the carrier SHA after one added record.

- Rule: POLICY.md, `Check`: "reproducible command or bounded inspection"; Public carriage: records cite sources "by immutable commit". `HEAD` is not an immutable commit.
- Handling: SL-0008 stays as written (the ledger is append-only). Readers use the pinned form: `python3 receipts/SL-0008-ascii-token-implementation-receipt/replay.py . 7b82bf7ef89faa3637311dd84d1c6ead293a0959 | diff - receipts/SL-0008-ascii-token-implementation-receipt/RESULTS.txt`. The Check of this record is pinned.

## Finding F2: the SL-0007 Source has no public carrier

SL-0007 cites, as its Source, "User authorization in the present work session". That text is not an immutable commit, content hash, public URL or repository-relative path.

- Rule: POLICY.md, Public carriage: unpublished material "remains in its owning workspace until an explicit public carrier is supplied"; records cite public sources by immutable commit, content hash, public URL or repository-relative path.
- Same class as the SL-0003 carriage repair, where the Source was moved onto public artifacts before publication.
- Repair: a public statement of the ruling by Anthony, or his confirmation in a record, with `Corrects: SL-0007` naming this source gap. Claude does not word the ruling for him.

## Bounds

- The replay runs in a fresh temporary clone of the carrier and checks the carrier's own SL-0004 matrix and SL-0005 probes; the SL-0008 replay is checked against its stored RESULTS.txt, not rewritten.
- The pinned Check of this record needs a clone with full history, so that the carrier SHA resolves.
