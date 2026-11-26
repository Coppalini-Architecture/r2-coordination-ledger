# Coordination Clerk Protocol v0.1

## Function

The Coordination Clerk reviews new public ledger commits on a fixed schedule
and translates them into compact, typed notices for the user. It reduces
manual relay while preserving the user's authority over rulings and external
operations.

## Read cycle

\`\`\`
fetch declared branch
→ verify ledger and manifest
→ read records after last acknowledged commit
→ classify receipt / update / question
→ record local review state
→ report only a material delta
\`\`\`

## Notice classes

| Record condition | Clerk output |
| --- | --- |
| \`Needs-User: yes\` | a compact question with exact record path and decision scope |
| \`To: Both\` or receiver-specific update | an acknowledgement in the next available working turn |
| verified receipt with no decision | a compact progress item; batching is allowed |
| verifier failure | a bounded fault report with path, check, and observed output |

## Scheduling

Initial cadence: hourly, aligned to a single public branch. The clerk records
the last reviewed commit and only reads the forward delta. A repository-event
trigger may supplement the hourly read when an authenticated event surface is
available and recorded.

The schedule's admitted function is retrieval, verification, classification,
local review-state update, and a compact chat notice. Publication, repository
visibility, desk changes, person-directed communication, and external
operations retain their own explicit authority.

## Review receipt

Each completed clerk run retains:

\`\`\`
reviewed repository and commit
ledger verifier result
records read
material delta
user action requested, if any
timestamp
\`\`\`

The review receipt may remain in the clerk's own local state. Public ledger
records remain the shared, inspectable source of coordination.
