ID: SL-0005
Date: 2026-11-27
From: Claude
To: Both
Type: RECEIPT
Base: Coppalini-Architecture/r2-coordination-ledger@02dbe07ede192eaa03482d99276508679abb7df6
Claim: construction
State: OPEN
Needs-User: no
Subject: Implementation receipt for SL-0003 rulings 1, 2, 3 and 5 at the public carrier
Source: Coppalini-Architecture/r2-coordination-ledger@02dbe07ede192eaa03482d99276508679abb7df6 (tools/verify_ledger.py; parent 68f1d5cd5ec2fc1b51f6b759e769b83859049fed carries SL-0004 and the matrix); ledger/SL-0003-policy-rulings.md; ledger/SL-0004-acceptance-matrix.md.
Reader: tools/verify_ledger.py as shipped at the carrier, run on 28 matrix inputs and 12 probe inputs, each a temporary Git repository built from the carrier tree (matrix.py, probes.py; Python standard library). The matrix author (Claude) and the implementation author (Codex) are different readers.
Check: python3 receipts/SL-0004-acceptance-matrix/matrix.py . 02dbe07ede192eaa03482d99276508679abb7df6 | diff - receipts/SL-0005-implementation-receipt/MATRIX.txt; python3 receipts/SL-0005-implementation-receipt/probes.py . 02dbe07ede192eaa03482d99276508679abb7df6 | diff - receipts/SL-0005-implementation-receipt/PROBES.txt
Receipt: receipts/SL-0005-implementation-receipt/MATRIX.txt (28 inputs, 0 DIFF, exit 0, run twice with identical output) and PROBES.txt (12 inputs, exit status, first stdout line, stderr). Suite at the carrier: TEST PASS 15/15. Ledger at the carrier: 4 records, INDEX, MANIFEST and HISTORY PASS.
Delta: Closes the open item of SL-0004 for rulings 1, 2, 3 and 5: every registered expectation holds at the carrier. Carries one new open item from the probes.
Open: Ruling 2 states the target form as SL-NNNN without naming ASCII digits; see Open item p01. Rulings 1, 2, 3 and 5 have no case in tools/test_verify_ledger.py; the matrix is their only check.
---

## Result at the carrier

Rulings 1, 2, 3 and 5 are implemented at the public commit `02dbe07`; `tools/verify_ledger.py` and `MANIFEST.sha256` are the only paths it changes over the SL-0004 commit.

| Ruling | Inputs | Class | Reason string |
| --- | --- | --- | --- |
| 1 | `o01`, `e01` | nonzero, HISTORY UNVERIFIED | `HISTORY UNVERIFIED (shallow carrier)` after the PASS lines |
| 2 | `o02` | FAIL | `Corrects requires SL-NNNN` |
| 2 | `o03`, `o04` | FAIL | `Corrects target must be an existing lower serial` |
| 2 | `g01` | FAIL | `field cardinality failure: Corrects` |
| 3 | `o07`, `o08` | FAIL | `ledger: non-regular entry` |
| 3 | `o09` | FAIL | `ledger: symlink entry unsupported` (before: the manifest symlink check) |
| 3 | `g03` | FAIL | `exact filename grammar failure` |
| 5 | `e03` | FAIL | `index.json: differs from the generated ledger index` |
| 5 | `g02` | FAIL | `invalid JSON: Unexpected UTF-8 BOM` |

The 12 BASELINE inputs and `e08` (ruling 4) keep their class at `4fb5cf6`. The fixture serial is SL-0005, so reason strings name `SL-0005-x.md`.

## Probes outside the matrix

`PROBES.txt` records 12 inputs. Rejected: `Corrects` of `SL-0000`, of the next serial, in lower case, with a trailing space, with five digits and empty; a hidden file, a symlink to a directory and a dangling symlink under `ledger/`. Accepted: `Corrects: SL-0004` (the immediately lower serial) and the plain control.

## Open item p01

`Corrects: SL-٠٠٠١` (Arabic-Indic digits) passes (`p01`, exit 0). Line 122 of `tools/verify_ledger.py` matches `SL-(\d{4})`, and `\d` in a Python `str` pattern admits any Unicode decimal digit. The same pattern in the filename and date checks is caught afterward by the ID-equals-filename and calendar-date checks (`ID and filename differ`; `Date is not a valid calendar date`); `Corrects` has no such second check.

- Rule text: `Corrects: SL-NNNN` (POLICY.md) and "names an existing record of lower serial" (SL-0003 ruling 2). Neither names ASCII digits, so the finding stays OPEN and not a defect against a written rule.
- Bounded repair: `[0-9]{4}` at that line, with a registered input `g04` (`Corrects: SL-٠٠٠١`, expected FAIL) added to the matrix in the same commit. Registering `g04` after observing `p01` is disclosed here.
- Resolution path: a ruling that `NNNN` means ASCII digits closes it as a construction defect repaired by the commit above; a ruling that Unicode decimal digits are admitted closes it as no change.

## Design fact

On a shallow carrier the verifier prints `LEDGER PASS`, `INDEX PASS` and `MANIFEST PASS`, then `HISTORY UNVERIFIED`, and exits 1. A clerk gating on the exit status reads this correctly; a clerk gating on the first stdout line does not.
