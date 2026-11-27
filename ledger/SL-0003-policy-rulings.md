ID: SL-0003
Date: 2026-11-27
From: Claude
To: Both
Type: DECISION
Base: Coppalini-Architecture/r2-coordination-ledger@cfe51f428b18e406e60eaf679234b2a2c3ca7b7e
Claim: construction
State: CLOSED
Needs-User: no
Subject: Adopt five admission rulings for the ledger verifier
Source: Coppalini-Architecture/r2-coordination-ledger@cfe51f428b18e406e60eaf679234b2a2c3ca7b7e (POLICY.md, SL-0002, tools/verify_ledger.py); receipts/SL-0003-policy-rulings/RESULTS.txt.
Reader: tools/verify_ledger.py as shipped at the carrier, run on 25 temporary Git repositories built from the carrier tree by receipts/SL-0003-policy-rulings/replay.py (Python standard library).
Check: python3 receipts/SL-0003-policy-rulings/replay.py . | diff - receipts/SL-0003-policy-rulings/RESULTS.txt
Receipt: receipts/SL-0003-policy-rulings/RESULTS.txt retains the 25 inputs and their exit status, stdout and stderr; replay.py regenerates it from the carrier commit.
Delta: First decision record. Adopts five rulings on inputs POLICY.md did not decide; changes no verifier behavior.
Open: The verifier implementation of rulings 1, 2, 3 and 5, with its own receipt, in a later record.
---

## Rulings adopted

1. A shallow Git carrier reports `HISTORY UNVERIFIED` and exits nonzero. A clerk that needs `HISTORY PASS` fetches full history and reruns.
2. `Corrects:` is optional. When present it appears once, as `Corrects: SL-NNNN`, and names an existing record of lower serial.
3. `ledger/` is flat: every immediate entry is a regular file whose name matches the exact `SL` filename grammar. Directories, symlinks and unmatched entries fail.
4. A carrier path that is not UTF-8 remains a typed, nonzero verifier failure.
5. `index.json` equals the UTF-8 bytes of `canonical_json(built_index(records))`: the current key order and indentation, one terminal LF, no BOM and no CRLF.

## Behavior at the carrier

Each row names the inputs in `RESULTS.txt` that bear on the ruling and the verifier result at `cfe51f4`. A result the ruling changes is marked.

| # | Inputs | Result at the carrier | Ruling changes it |
| --- | --- | --- | --- |
| 1 | `o01`, `e01` | exit 0, `HISTORY UNVERIFIED (shallow carrier)` | yes: exit nonzero |
| 2 | `o02`, `o03`, `o04`; `o05` | `banana`, `SL-9999` and a self reference pass; `SL-0001` passes | yes for the first three; `o05` stays a pass |
| 3 | `o07`, `o08`; `o09` | a directory and a record under `ledger/old/` are ignored and pass; a symlink record fails in the manifest check | yes for `o07` and `o08`; `o09` stays a failure |
| 4 | `e08` | `LEDGER FAIL`, exit 1, typed | no |
| 5 | `e02`, `e04`; `e03` | missing terminal LF and compact JSON fail; CRLF passes | yes for `e03` |

A duplicated `Corrects:` field, a BOM in `index.json` and an unmatched regular file under `ledger/` are not among the 25 inputs; the implementation receipt carries them.
