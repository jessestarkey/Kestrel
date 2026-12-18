# DI-4.5.1: Storage Baseline Drift Detection and Alerting

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-4.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-6(1) (partial) |

## What Was Done

The storage monitor checks every cloud storage account and database server against the storage baselines each hour. It reads Azure Policy's compliance states for the network and logging areas, the two the storage baselines extend. Encryption stays under the KMP. A production storage or database service found open to public access or outside its network isolation is a high finding.

Some areas are held by an OpenTofu module setting rather than a policy, so no policy state shows them. The register names what catches a live change in each, the plan gate in code, and the cloud change detection or a Defender recommendation outside code. The register check fails any watched area that is neither readable nor covered this way. The on-premises data lake zones stay with the bucket policy job of DI-3.3.

Items to confirm on a live system:
- The key import host's Azure sign-in holds Reader at the KESTREL management group and can run the three Resource Graph queries, owned by the Platform Team, by 2028-12-15.

## Artifacts

| Artifact | Kind |
|---|---|
| [The configuration monitoring register](https://github.com/jessestarkey/Kestrel/blob/main/infra/drift/monitoring.yaml) | Real, in this repository |
| [The drift job](https://github.com/jessestarkey/Kestrel/blob/main/infra/drift/drift.py), [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/drift/test_drift.py), and [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/verify-configuration-drift.yml) | Real, in this repository |
| [The drift detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/configuration-drift.yaml) | Real, in this repository |
| [The storage baselines](https://github.com/jessestarkey/Kestrel/blob/main/infra/storage/baselines.yaml) | Real, in this repository |
| [CMP, Section 4](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan) | Real, in this repository |
| The hourly drift results, service desk requests, and dashboards in Splunk | Notional, would exist in a live system |

## How It Was Verified

- In the drift job's test, a production storage account open to public access is high, and a storage encryption policy is left to the KMP.
- The register check passes, and its test rejects 21 broken registers, such as a class no monitor watches, storage watching encryption, and a deadline apart from CMP Section 6. One case adds encryption to the storage monitor, and another removes a mechanism-held area's catcher.
