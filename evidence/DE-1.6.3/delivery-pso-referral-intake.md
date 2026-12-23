# Delivery: Insider Threat Referral Intake

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from the PSO's insider threat program would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | The PSO's insider threat program |
| Delivered | The program's terms for receiving KESTREL's insider threat referrals, the hub that reviews them, and how a substantiated security incident returns to KESTREL (notional) |
| Delivery date | DATE-PENDING |
| Received by | Security Team, with ISSM Marcus Oyelaran |
| Unblocks | DE-1.6.3 |

## What Was Delivered

The PSO's program agreed to receive referrals through a restricted Insider Threat Referral request type in KESTREL's service desk. Only the PSO, the ISSM, and the Security Team lead can see those requests. A referral names the account, the tier, the indicator classes, and the window, and carries no record content. Within five business days the PSO convenes the insider threat hub of the PSO, program counsel, the privacy officer, and the ISSM. The hub asks the Security Team for the records it needs and decides the case under the PSO's authority.

- The PSO correlates its own indicators, such as personnel security reports, inside its program, and never sends them to KESTREL.
- A case the hub finds to be a security incident returns to the ISSM, who declares it under IRP Section 2.

## What It Allows KESTREL to Build

- The correlation report, the case lookup, and the investigation workflow in `infra/detection/behavior.yaml` (DE-1.6.3).
- IRP Section 2's insider threat cases paragraph.

## Limits and Open Terms

- The hub's own case records stay with the PSO, so KESTREL's evidence of a case is the referral request and the records the Security Team supplied.
- The request type's restriction is confirmed in the service desk before the first referral is sent.
