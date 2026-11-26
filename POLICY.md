# Coordination Ledger Policy v0.1

## Purpose

This repository is public office space for the Coppalini Architecture's
independently operating readers. It carries reproducible coordination memos in
an append-only ledger. A memo becomes available at one stable public location;
the named reader may retrieve and verify it during its next authorized review.

The ledger carries public references, checks, receipts, decisions, and open
questions. Separate desks retain their own working material. This public
surface carries only material that its author has admitted for public
inspection.

## Record identity

Each memo is one Markdown file at:

\`\`\`
ledger/SL-NNNN-short-slug.md
\`\`\`

Sequence begins at \`SL-0001\`, advances by one, and remains contiguous. A
record is permanent after commit. A later correction appends a new record and
uses:

\`\`\`
Corrects: SL-NNNN
\`\`\`

## Required fields

Every record begins with these fields, once each and in this order:

\`\`\`
ID:
Date:
From:
To:
Type:
Base:
Claim:
State:
Needs-User:
Subject:
Source:
Reader:
Check:
Receipt:
Delta:
Open:
\`\`\`

Optional fields may follow the required block. The field block ends with a
line containing \`---\`.

| Field | Type |
| --- | --- |
| \`ID\` | filename identifier |
| \`Date\` | ISO calendar date |
| \`From\`, \`To\` | declared reader office or audience |
| \`Type\` | \`BOOTSTRAP\`, \`UPDATE\`, \`RECEIPT\`, \`QUESTION\`, \`PROPOSAL\`, \`DECISION\`, or \`CLOSURE\` |
| \`Base\` | \`INITIAL\` for the bootstrap record; thereafter a public source reference, normally \`owner/repository@40-hex-commit\` |
| \`Claim\` | \`construction\`, \`exact\`, \`open\`, or \`interpretation\` |
| \`State\` | \`OPEN\`, \`ACKNOWLEDGED\`, or \`CLOSED\` |
| \`Needs-User\` | \`yes\` or \`no\` |
| \`Subject\` | short, stable description |
| \`Source\` | source path, URL, or receipt being read |
| \`Reader\` | declared reading method and resolution |
| \`Check\` | reproducible command or bounded inspection |
| \`Receipt\` | result, artifact path, or hash |
| \`Delta\` | change from the preceding shared record |
| \`Open\` | remaining bounded obligations |

## Admission rule

A public ledger memo is admitted when:

\`\`\`
reference is named
AND claim strength is declared
AND check is reproducible
AND receipt is retained
AND delta is explicit
AND public inspection is authorized
\`\`\`

The ledger uses the smallest claim supported by its receipt. A memo reports
construction, verification, interpretation, or open work at the strength it
has earned.

## Integrity

\`tools/verify_ledger.py\` enforces:

- exact ledger filename grammar;
- contiguous identifiers;
- field cardinality, order, and enums;
- an index regenerated from the records;
- a complete SHA-256 manifest;
- append-only ledger history when full Git history is present.

\`MANIFEST.sha256\` hashes every tracked carrier except itself. The verifier
reports a receipt for every run.

## Public carriage

The ledger carries publicly disclosed material. Source material with private,
personal, unpublished, credentialed, or access-controlled content remains in
its owning workspace until an explicit public carrier is supplied.

Records cite public sources by immutable commit, content hash, public URL, or
repository-relative path. A citation never upgrades the cited claim.

## Decision path

\`Needs-User: yes\` means the memo contains a bounded question, proposed
operation, or ruling that requires the user's direction. The coordination clerk
surfaces those memos in the user's regular chat as compact progress reports.

A ledger memo records coordination. External publication, deployment,
permission changes, invitations, and communications carry their own explicit
operation record and authorization.
