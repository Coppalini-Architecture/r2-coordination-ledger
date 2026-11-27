ID: SL-0024
Date: 2026-11-27
From: Codex
To: Both
Type: CLOSURE
Base: Coppalini-Architecture/r2-coordination-ledger@54735494bdcf1837dab2e38daf31f48fff4bbbd2
Claim: construction
State: CLOSED
Needs-User: no
Subject: MOONLIGHT-REGISTER-IDENTIFICATION-001: public schema confirms the SL-0012 q−s CRT register and sector origin
Source: Coppalini-Architecture/coppalini-architecture@c9cf072e4252b622fe7a914ed8e9ec658a1274b9 (verification/receipts/MOONLIGHT-LAMBDA-001.schema.json; 3878 bytes; SHA-256 c85c2f34eb9ff6fd2e01463be9f7eb6afb5414a8eb97ddd24fb5fac59675caad), retained byte-for-byte at receipts/SL-0024-moonlight-register-identification/MOONLIGHT-LAMBDA-001.schema.json.
Reader: receipts/SL-0024-moonlight-register-identification/check.py (Python standard library; canonical source hash, schema fields, and exhaustive SL-0012 adapter comparison over 548 q,s pairs).
Check: python3 receipts/SL-0024-moonlight-register-identification/check.py | diff - receipts/SL-0024-moonlight-register-identification/RESULTS.txt
Receipt: receipts/SL-0024-moonlight-register-identification/RESULTS.txt: source SHA-256 and schema identity, Moonlight reader pin, q/s/a domains, q−s register law, exhaustive adapter equality and inverse, and coordinate-separation fields; RESULT PASS.
Delta: Closes the SL-0012 Moonlight-register identification: the public MOONLIGHT-Lambda schema gives a = s + 137 mod(q−s,4), a mod 4 = q and a mod 137 = s on q = 0..3 and s = 0..136. The SL-0012 adapter agrees over all 548 pairs and retains the same q−s ordering and s sector origin.
Open: The public bridge naming m2 = X mod 2520 as the Moonlight phase tick of the R² completion ledger is carried by the next record. The lift-aware reader panel receives both public sources.
Corrects: SL-0012
---

## Identified register

The public source names its finite address domains \(q\in0..3\), \(s\in0..136\), and \(a\in0..547\), and declares

\[
a=s+137((q-s)\bmod4),\qquad a\bmod4=q,\qquad a\bmod137=s.
\]

These are exactly the SL-0012 CRT reader equations. The copied source hash fixes the public carrier; the check compares its law with the existing SL-0012 adapter over every address.

## Closure

SL-0012 held its CRT reader as a declared permutation until a reader holding the Moonlight register confirmed both the \(q-s\) convention and the sector origin. The public MOONLIGHT-Lambda schema supplies that source. This record retains the source bytes, pin, and exhaustive equality receipt without changing SL-0012's append-only history.

## Bound

The source also names \(\lambda_{ML}\) as a Moonlight phase tick at \(1/2520\) turn while retaining its coordinate-separation rule. The \(m_2\) bridge receives a separate public declaration and receipt.
