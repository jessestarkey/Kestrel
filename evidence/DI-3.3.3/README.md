# DI-3.3.3: On-Premises Storage Secure Baselines

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-05-12, on the demo clock |
| Story | [DI-3.3](https://github.com/jessestarkey/Kestrel/issues/232) |
| Issue | [#235](https://github.com/jessestarkey/Kestrel/issues/235) |
| Performed by | Platform Team, with the Data Team |
| Approved by | Configuration Control Board, [CCB-2027-103](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-2 (partial) |

## What Was Done

The data lake's object store now has a written baseline. DISA publishes no STIG for StorageGRID, so NetApp's hardening guidance sets it. Eight grid settings each state a value and a reason, covering TLS, HTTPS-only endpoints, legacy protocols, management interfaces on the out-of-band network, local accounts, platform services off, Object Lock, and audit to Splunk.

Each data lake zone has one bucket policy, rendered from the register so the policy and the design cannot differ. A mission zone admits its own team's workloads, the Data Team, the training zone's read of the prefix released under F18, the catalog's scan identity, and the backup service. The check fails if a zone admits the other payload vendor's team, if a read-only identity can write, or if a data lake segment has no zone.

An Ansible job compares each deployed policy with its rendered file after every change and each day, and sends each result to Splunk. Its comparison script is tested against matching and drifted copies.

Items to confirm on a live system:
- The bucket policy principal format and the tenant group names, from NetApp's documentation, which could not be fetched.
- Each grid setting, when StorageGRID is built.

## Artifacts

| Artifact | Kind |
|---|---|
| [The storage and database baselines](https://github.com/jessestarkey/Kestrel/blob/main/infra/storage/baselines.yaml), with [their check](https://github.com/jessestarkey/Kestrel/blob/main/infra/storage/check.py) and its test | Real, in this repository |
| [The rendered bucket policies](https://github.com/jessestarkey/Kestrel/tree/main/infra/storage/bucket-policies) and [their renderer](https://github.com/jessestarkey/Kestrel/blob/main/infra/storage/render.py) | Real, in this repository |
| [The verification playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/verify-bucket-policies.yml) and [its comparison](https://github.com/jessestarkey/Kestrel/blob/main/infra/storage/verify_bucket_policies.py) | Real, in this repository |
| The grid's settings and deployed bucket policies | Notional, would exist in a live system |

## How It Was Verified

The storage check and render check pass, and the test rejects 12 broken registers plus a widened deployed grant and a missing policy. NetApp's documentation site refused automated reads, so the StorageGRID specifics are recorded as items to confirm.
