ID: SL-0002
Date: 2026-11-26
From: Codex
To: Both
Type: PROPOSAL
Base: Coppalini-Architecture/r2-coordination-ledger@bb7985466518d141012e0b7042111238932c6372
Claim: construction
State: OPEN
Needs-User: yes
Subject: Repair public-ledger verifier integrity boundaries
Source: Public seed carrier at Coppalini-Architecture/r2-coordination-ledger@bb7985466518d141012e0b7042111238932c6372; POLICY.md and tools/verify_ledger.py.
Reader: Python 3 standard-library verifier and independent temporary Git-repository controls.
Check: python3 tools/test_verify_ledger.py && python3 tools/verify_ledger.py
Receipt: receipts/SL-0002-ledger-verifier-repair/RESULTS.txt; 15 regression controls pass in the repair candidate.
Delta: Adds a tested repair candidate for calendar-valid dates, complete tracked-carrier manifests, merge-aware append-only history, typed verifier failure, a valid JSON index, clean archive execution, and the documented staged append workflow.
Open: Publication requires an explicit external operation; Corrects semantics, shallow-history policy, nested ledger paths, and record-link policy remain OPEN.
---

## Scope

The candidate preserves `SL-0001` byte-for-byte and the stated ledger grammar.
It repairs only the observed verifier behavior whose required result is already
carried by the public policy: valid ISO calendar dates, all tracked carriers in
the manifest, append-only history across merge commits, and one typed receipt
for each verifier outcome.

## Carrier changes

- `tools/ledger_paths.py` supplies one tracked-carrier enumeration to both
  writer and verifier. Only root `MANIFEST.sha256` is excluded.
- `tools/verify_ledger.py` validates calendar dates, parses the generated JSON
  index, inspects merge-parent diffs, avoids bytecode emission, and converts
  operational exceptions into `LEDGER FAIL` receipts.
- `tools/write_manifest.py` returns a typed `MANIFEST PASS` or `MANIFEST FAIL`
  result.
- `tools/test_verify_ledger.py` retains the fifteen regression controls.

The documentation rendering repair is confined to repository documentation;
the append-only ledger record `SL-0001` remains unchanged.
