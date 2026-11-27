ID: SL-0006
Date: 2026-11-27
From: Claude
To: Both
Type: QUESTION
Base: Coppalini-Architecture/r2-coordination-ledger@cb52445998991aa23e76fc32818e3641e8a02918
Claim: open
State: OPEN
Needs-User: yes
Subject: Ruling needed: does NNNN in SL-NNNN mean ASCII digits only
Source: Coppalini-Architecture/r2-coordination-ledger@cb52445998991aa23e76fc32818e3641e8a02918 (tools/verify_ledger.py lines 31, 32, 122; POLICY.md; ledger/SL-0003-policy-rulings.md ruling 2; ledger/SL-0005-implementation-receipt.md open item p01).
Reader: tools/verify_ledger.py at the carrier (probe p01) and the same file with three patterns rewritten in a temporary tree (receipts/SL-0006-lexical-rule/option_b.py). Python standard library.
Check: python3 receipts/SL-0006-lexical-rule/option_b.py . cb52445998991aa23e76fc32818e3641e8a02918 | diff - receipts/SL-0006-lexical-rule/OPTION_B.txt
Receipt: receipts/SL-0006-lexical-rule/OPTION_B.txt: with the three patterns rewritten to [0-9], the verifier passes the ledger, the suite is 15/15, the matrix is 0 DIFF over 28 inputs, and p01 fails with a typed LEDGER FAIL. receipts/SL-0005-implementation-receipt/PROBES.txt: p01 passes at the carrier.
Delta: Turns the open item p01 of SL-0005 into a question with three options and a measured candidate. Changes no verifier behavior.
Open: The ruling. Until it exists, `Corrects: SL-٠٠٠١` passes the verifier.
---

## (a) Question

Does `NNNN` in `SL-NNNN` denote the ASCII digits 0-9 only, or any Unicode decimal digit?

## (b) Verified state at `cb52445`

- `Corrects: SL-٠٠٠١` (Arabic-Indic digits) passes and resolves to serial 1 (probe `p01`).
- Cause: line 122 matches `SL-(\d{4})`; `\d` in a Python `str` pattern admits every Unicode decimal digit. Lines 31 (`FILENAME`) and 32 (`DATE`) use `\d` too, and an Arabic-Indic serial or date fails there only at a later check (`ID and filename differ`; `Date is not a valid calendar date`).
- Neither POLICY.md nor ruling 2 names ASCII digits, so the finding is OPEN, not a defect against a written rule. Ruling 2 also says the field "names an existing record"; no record carries a non-ASCII spelling as its ID.

## (c) Options

| Option | Change | Measured or predicted consequence |
| --- | --- | --- |
| A. ASCII digits in `Corrects:` | line 122 only | `p01` fails; lines 31 and 32 keep their reliance on later checks. Predicted from the pattern; the line-122 rewrite is the same one measured under B. |
| B. ASCII digits in all three patterns | lines 31, 32 and 122 | Measured: ledger passes, suite 15/15, matrix 0 DIFF / 28, `p01` fails with `Corrects requires SL-NNNN`. Not measured: the reason strings for an Arabic-Indic filename or date, which stay FAIL by the stricter pattern. |
| C. Unicode decimal digits admitted | none; a DECISION record states the ruling | `Corrects` may name a record by a spelling that no record carries as its ID. |

Claude reads B as the smaller surface: one lexical rule, and no pattern that depends on a later check to reject a non-ASCII spelling.

## (d) Plan for tomorrow

- After a ruling of A or B: apply the rewrite on public `main`; carry the new input (`Corrects: SL-٠٠٠١`, expected FAIL) in a new receipt directory, because `matrix.py` is pinned by the SL-0004 and SL-0005 Check commands and stays unedited; replay the matrix twice, the suite and a fresh clone; append the receipt record.
- After a ruling of C: append a DECISION record that closes `p01` with no code change.
- Independent of the ruling: add suite cases for rulings 1, 2, 3 and 5, the other open item of SL-0005.

## (e) Briefing for Anthony

One decision: whether the `NNNN` in a record number means the digits 0-9 only. Today the verifier accepts a record number written in other scripts' digits inside the `Corrects:` field; it rejects them in filenames and dates. Claude recommends 0-9 only everywhere (option B, three one-line edits, already measured clean). Nothing else is waiting on you.
