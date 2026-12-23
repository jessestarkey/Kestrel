# Delivery: Same-Day Badge Removal at the PSO's Sites

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from the PSO would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | The PSO, for the physical access control systems at the mission data center and both operating sites |
| Delivered | A memorandum accepting KESTREL's Physical Access Removal request as the trigger for removing a departed person's KESTREL areas within 4 hours (notional) |
| Delivery date | DATE-PENDING |
| Received by | Security Team, with IT Operations |
| Unblocks | ID-1.10.2 |

## What Was Delivered

The PSO agreed to three terms for the data center and the two operating sites. First, each badge office reads the Physical Access Removal requests in the service desk through the access proxy, as it already reads the daily roster. Second, it removes every KESTREL area from the badge carrying the request's DoD ID number within 4 hours of the request. Third, the PSO's security desk works the requests that arrive while a badge office is closed, so the 4 hours run through nights and weekends.

- A request for a person who holds no area at a site is closed there with nothing to do.
- The badge office records each removal in its own system and closes the request with the time it acted.

## What It Allows KESTREL to Build

- The removal task in `infra/ansible/sync-personnel.yml`, opened on each departure (ID-1.10.2).
- The lifecycle section of `infra/identity/pacs.yaml` and AMP Section 4's removal paragraph.

## Limits and Open Terms

- The 4 hours start when the request is opened, which is within an hour of the personnel source's termination event.
- The removal covers KESTREL's areas only. Building access outside them stays under the PSO's own separation process.
