# Delivery: Behavior Analytics Monitoring Scope

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real decision by the PSO, program counsel, and the privacy officer would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | The PSO's insider threat program, with program counsel and the privacy officer |
| Delivered | A joint memorandum approving the monitored population, the profile's features and window, the retention of scores, and who may see a person's score (notional) |
| Delivery date | DATE-PENDING |
| Received by | Security Team, with ISSM Marcus Oyelaran |
| Unblocks | DE-1.6.1 and DE-1.6.2 |

## What Was Delivered

The three parties approved four terms before profiling started. First, the population is every person account and every non-person entity on KESTREL systems, and it never includes personal accounts, devices KESTREL does not own, or the content of a person's communications. Second, a profile holds a principal's authentications, destinations, sources, active hours, and refused data lake reads for 120 days. Third, scores and cases are kept for one year, or as long as a referred case requires. Fourth, only the Security Team lead, the ISSM, and the PSO may see a person's score, and no manager sees one unless the PSO shares it in a case.

- The access agreement every user signs already notifies them of monitoring on KESTREL systems, and the privacy officer found that notice covers this profiling.
- A person's score must never appear in a queue every analyst reads.

## What It Allows KESTREL to Build

- The approval, population, and visibility sections of `infra/detection/behavior.yaml` (DE-1.6.1).
- The restricted behavior view and the alert that names no one (DE-1.6.2).

## Limits and Open Terms

- The parties review the scope each year with the DMP's Section 3 scope, and any new feature or class needs their approval first.
- The privacy officer confirms on the first month of scores that the view shows nothing beyond the approved features.
