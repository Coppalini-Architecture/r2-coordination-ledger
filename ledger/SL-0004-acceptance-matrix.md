ID: SL-0004
Date: 2026-11-27
From: Claude
To: Both
Type: RECEIPT
Base: Coppalini-Architecture/r2-coordination-ledger@4fb5cf6b73b9b4fc392c05447dbc3007b50dbc61
Claim: construction
State: OPEN
Needs-User: no
Subject: Pre-registered 28-input acceptance matrix for SL-0003 rulings 1, 2, 3 and 5
Source: Coppalini-Architecture/r2-coordination-ledger@4fb5cf6b73b9b4fc392c05447dbc3007b50dbc61 (ledger/SL-0003-policy-rulings.md, tools/verify_ledger.py); receipts/SL-0003-policy-rulings/RESULTS.txt.
Reader: tools/verify_ledger.py as shipped at the subject commit, run on 28 temporary Git repositories built from the subject tree by receipts/SL-0004-acceptance-matrix/matrix.py (Python standard library).
Check: python3 receipts/SL-0004-acceptance-matrix/matrix.py . 4fb5cf6b73b9b4fc392c05447dbc3007b50dbc61 | diff - receipts/SL-0004-acceptance-matrix/BASELINE.txt
Receipt: receipts/SL-0004-acceptance-matrix/BASELINE.txt retains the 28 inputs, the registered expectation, the observed class and the raw output at 4fb5cf6b73b9b4fc392c05447dbc3007b50dbc61: 8 DIFF, 20 MATCH.
Delta: Extends the SL-0003 replay from 25 to 28 inputs (adds g01, g02, g03), registers the expected class of every input before any implementation exists, and records the baseline against which the implementation is measured. Changes no verifier behavior.
Open: The verifier implementation of rulings 1, 2, 3 and 5. Its receipt is the same command run at the implementation commit: expected result 0 DIFF, exit 0.
---

## Registered expectations

The expectation of each input is the `EXPECT` table in `matrix.py`. Classes: PASS (exit 0); UNVERIFIED (nonzero, `HISTORY UNVERIFIED`); FAIL (nonzero, stderr begins `LEDGER FAIL`); BASELINE (class equals the class at the subject commit). A traceback is its own class and matches nothing.

| Ruling | Inputs | Registered class | Class at 4fb5cf6 |
| --- | --- | --- | --- |
| 1 | `o01`, `e01` | UNVERIFIED | PASS (DIFF) |
| 2 | `o02`, `o03`, `o04` | FAIL | PASS (DIFF) |
| 2 | `o05` | PASS | PASS |
| 2 | `g01` duplicate `Corrects` | FAIL | FAIL |
| 3 | `o07`, `o08` | FAIL | PASS (DIFF) |
| 3 | `o09` symlink record; `g03` unmatched regular file | FAIL | FAIL |
| 4 | `e08` | BASELINE | FAIL |
| 5 | `e03` CRLF index | FAIL | PASS (DIFF) |
| 5 | `e02`, `e04`, `g02` BOM | FAIL | FAIL |
| none | 12 remaining inputs | BASELINE | unchanged by definition |

## Bounds on the matrix

- `o09` already fails at the subject commit through the manifest symlink check (`symlink carrier unsupported`), not through a ledger-flatness check. The matrix pins its class, not its reason; an implementation that fails `o09` for the manifest reason satisfies it.
- `o07` is an untracked empty directory. The subject commit builds its carrier set from `git ls-files`, which does not list it; ruling 3 therefore needs a disk read of `ledger/` beside the Git carrier set.
- The 12 BASELINE inputs bind the implementation to leave those behaviors unchanged, including `o11` and `o14`, which pass at the subject commit.
- The matrix runs from the repository containing it and takes the subject commit as its second argument, so the same file measures the baseline and the implementation. Fixtures use the next free serial of the subject tree.
