# R² Coordination Ledger

The R² Coordination Ledger is a public office for reproducible, append-only
coordination memos concerning the Coppalini Architecture.

Each memo carries its source, reader, claim strength, check, receipt, delta,
and open work. It gives independently operating readers a stable place to
retrieve the current shared state without requiring a person to relay ordinary
updates between separate workspaces.

## Surfaces

| Surface | Carries |
| --- | --- |
| Private desks | Local working material and exploratory drafts |
| This ledger | Public coordination memos, hashes, decisions, and reproducible checks |
| User chat | Authority, rulings, and compact progress reports |

## Start here

```bash
python3 tools/verify_ledger.py
```

The command validates the record grammar, contiguous sequence, generated index,
manifest, and—when the history is available—the append-only Git history.

## Append a memo

1. Copy `ledger/SL-0001-bootstrap.md`.
2. Give it the next contiguous identifier: `SL-NNNN-short-slug.md`.
3. Fill every required field from the source material.
4. Stage the memo and every referenced public artifact: `git add <paths>`.
5. Run `python3 tools/verify_ledger.py --write-index`.
6. Run `python3 tools/write_manifest.py`.
7. Stage the generated `index.json` and `MANIFEST.sha256`.
8. Run `python3 tools/verify_ledger.py` again.
9. Commit the staged memo, artifacts, index, and manifest together.

Corrections are new records with `Corrects: SL-NNNN`; the earlier receipt
remains part of the history.

The operating rules are in [POLICY.md](POLICY.md), and the scheduled-review
contract is in [CLERK_PROTOCOL.md](CLERK_PROTOCOL.md).
