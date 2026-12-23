# Delivery: Write Access to the CSSP's Contribution Collection

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from the CSSP would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | The CSSP, under its service agreement |
| Delivered | Write access for KESTREL's contribution playbook to the CSSP's TAXII 2.1 contribution collection, and the CSSP's handling terms for what KESTREL contributes (notional) |
| Delivery date | DATE-PENDING |
| Received by | ISSM Marcus Oyelaran |
| Unblocks | RK-2.3.1 |

## What Was Delivered

The CSSP granted the Splunk SOAR contribution playbook's service identity write access to a contribution collection beside the indicator collection KESTREL already reads. The delivery covers three subjects.

First, what the CSSP accepts. It accepts STIX 2.1 indicators signed with the contributor's own identity, each marked TLP:GREEN or TLP:AMBER, with a confidence and a valid_until. It refuses an unmarked indicator rather than guessing its handling.

Second, where contributions go. The CSSP vets each contribution against its own holdings and relays what it keeps to DoD's sharing community. It strips the contributor's identity before relaying when the marking is TLP:AMBER.

Third, how it is reached. The collection is served over F31, the same flow as the indicator collection, so no new interconnection is needed.

## What It Allows KESTREL to Build

- The outbound release rules in the threat intelligence register, and the release check in the indicator script (RK-2.3.1).
- The contribution path through the CSSP, the only membership KESTREL contributes to (RK-2.3.1).

## Limits and Open Terms

- The CSSP decides what it relays further, and KESTREL is not told which contributions reached other organizations.
- The contribution playbook in Splunk SOAR stays notional until the collection is reached on a live system.
