# NE-1.1.4: Firewall/Routing Configuration Drift Detection and Alerting

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-1.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-6(1) (partial) |

## What Was Done

A nightly pipeline job plans the Panorama root and the ACI root against the live devices with the committed code. Any change the plan would make, or any resource changed outside OpenTofu since the last apply, fails the job.

The job's report names each drifted resource. Splunk raises a failed scan to the Platform Team and the Security Team, and raises a second finding when a day passes without a clean scan of both roots.

The job runs on the release runner, the one identity F35 admits to the management interfaces. Its Panorama key belongs to an administrator role that commits nothing, and its APIC certificate to a read-only user, so the scan cannot change what it reads. Both credentials and the roots' state passphrases are registered vault secrets that only the release runner reads.

Items to confirm on a live system:
- The Panorama read-only administrator role and its API key exist, owned by the Platform Team, by 2028-09-30.
- The APIC read-only drift user and its certificate exist, owned by the Platform Team, by 2028-09-30.
- Each firewall's running configuration matches what Panorama last pushed. The scan compares Panorama with the code, and Panorama's own sync status covers the last step. Owned by the Platform Team, by 2028-09-30.
- A plan against the live devices with no changes made reports no drift, so no attribute the provider reads back differs from the code. Owned by the Platform Team, by 2028-09-30.

## Artifacts

| Artifact | Kind |
|---|---|
| [The drift scan template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/network-drift.gitlab-ci.yml) | Real, in this repository |
| [The drift reporter](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/network_drift.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_network_drift.py) | Real, in this repository |
| [The drift detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/network-drift.yaml) | Real, in this repository |
| [The pipeline credentials register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/credentials.yaml) and [the secrets register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/secrets.yaml) | Real, in this repository |
| [CMP, Section 8, Network Architecture and Segmentation](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#8-network-architecture-and-segmentation) | Real, in this repository |
| The nightly scan runs and their reports | Notional, would exist in a live system |

## How It Was Verified

- The reporter's test fails a plan with drift, an edit on a device, a deleted object, or a replaced endpoint group, and passes a clean plan and a data source read.
- The pipeline credentials check, the secrets check, and the workload check pass with the new credentials. The Splunk check passes with the job kept and the detections rendered.
