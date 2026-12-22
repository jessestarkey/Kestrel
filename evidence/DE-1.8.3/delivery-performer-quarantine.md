# Delivery: Security quarantine notices from the performer's device management

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from the performer's device management team would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | The performer's device management team, under the performer agreement |
| Delivered | A notice to the Security Team within an hour whenever a laptop that reaches KESTREL is quarantined for a security reason, naming the user and the reason (notional) |
| Delivery date | DATE-PENDING |
| Received by | Security Team |
| Unblocks | DE-1.8.3 |

## What Was Delivered

KESTREL manages no performer laptop, so it sees a laptop's compliance only as a sign-in refused outside the performer's managed egress. The performer now also tells the Security Team when it quarantines a laptop for malware, tampering, or a failed integrity check.

- Each notice names the user, the laptop, the reason, and the time of quarantine.
- Quarantines for routine reasons, such as a missed patch, are not sent, since the egress already refuses those laptops.

## What It Allows KESTREL to Build

- The risky sign-in pattern for a laptop that suddenly reports as non-compliant (DE-1.8.3), with the reason the egress refusal alone cannot give.
- An analyst can tie a burst of refused sign-ins to a security quarantine rather than to a lapsed patch.

## Limits and Open Terms

- The notice reaches the Security Team's queue by email until the performer can send it to an API.
- The performer decides what counts as a security reason, and its list is reviewed at the annual agreement review.
