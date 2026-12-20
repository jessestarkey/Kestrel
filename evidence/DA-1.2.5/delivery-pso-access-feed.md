# Delivery: Access Eligibility Feed from the PSO

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from the PSO would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | The PSO, who keeps each person's access record |
| Delivered | A daily access eligibility extract, and an event for each suspension, withdrawal, debriefing, or restoration (notional) |
| Delivery date | DATE-PENDING |
| Received by | Data Team lead |
| Unblocks | DA-1.2.5 |

## What Was Delivered

The PSO agreed to send each KESTREL person's access eligibility, as eligible, suspended, or withdrawn, in a daily extract. Each change also arrives as an event when the PSO records it, so a suspension reaches the decision service within four hours rather than the next day. The value is written to the account's access eligibility mark in Entra ID, which the attribute feed register names.

## What It Allows KESTREL to Build

- The access eligibility attribute and the policy's eligibility rule (DA-1.2.5).
- Withdrawing a suspended or debriefed person's access without waiting for the account to be disabled.

## Limits and Open Terms

- KESTREL sees only the eligibility value, never the investigation or the adjudication behind it.
- A person missing from the extract counts as withdrawn, so a late extract denies access rather than keeping stale access. The feed halts for review when an extract would withdraw more than a tenth of its holders at once.
- The extension attribute the value is written to is Notional until the identity team confirms it is free in the live tenant.
