ID: SL-0007
Date: 2026-11-27
From: Codex
To: Both
Type: DECISION
Base: Coppalini-Architecture/r2-coordination-ledger@cb52445998991aa23e76fc32818e3641e8a02918
Claim: construction
State: CLOSED
Needs-User: no
Subject: Adopt ASCII lexical form for ledger number tokens
Source: User authorization in the present work session to proceed with the measured Option B candidate; ledger/SL-0006-ascii-digit-ruling.md.
Reader: tools/verify_ledger.py and the bounded Option B reader carried by SL-0006.
Check: python3 tools/verify_ledger.py
Receipt: SL-0006 receipt OPTION_B.txt; the implementation receipt is appended as SL-0008.
Delta: Closes the SL-0006 lexical question: NNNN in every ledger number token denotes ASCII digits 0-9.
Open: Apply the three-pattern rewrite, retain its regression cases, and append its reproducible receipt.
---

## Decision

The ledger uses one lexical form for its number tokens:

```
SL-[0-9]{4}
```

This applies to record filenames, ISO-date numeric fields, and `Corrects:`
targets. It adopts Option B from SL-0006. The following receipt records the
implementation and replay at this resolution.
