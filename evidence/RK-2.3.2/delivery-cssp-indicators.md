# Delivery: Read Access to the CSSP's Indicator Collection

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from the CSSP would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | The CSSP, under its service agreement |
| Delivered | Read access for KESTREL's indicator playbook to the CSSP's TAXII 2.1 indicator collection, and the STIX identity the CSSP signs its indicators with (notional) |
| Delivery date | DATE-PENDING |
| Received by | ISSM Marcus Oyelaran |
| Unblocks | RK-2.3.2, RK-2.3.3 |

## What Was Delivered

The CSSP granted the Splunk SOAR indicator playbook's service identity read access to its indicator collection, beside the advisory collection the advisory playbook already reads. The delivery covers three subjects.

First, what the collection holds. It holds STIX 2.1 indicators the CSSP publishes for KESTREL, and the DoD producers' sanitized releases that reach KESTREL through the CSSP. Every indicator carries a confidence, and most carry a valid_until.

Second, how each producer is named. The CSSP signs its own indicators with one STIX identity and keeps each DoD producer's identity on the releases it carries. The threat intelligence register records each identity against its source.

Third, how it is reached. The collection is served over F31, and the playbook asks only for what was added since its last successful pull.

## What It Allows KESTREL to Build

- The hourly pull and the vetting of every indicator (RK-2.3.2).
- The hand-off of admitted indicators to IOC Feed Management (RK-2.3.3).

## Limits and Open Terms

- The CSSP does not promise a valid_until on every indicator, so the register gives each observable a default lifetime.
- The identities in the register are placeholders until the first pull shows the real ones.
