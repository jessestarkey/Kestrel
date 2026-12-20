# NE-1.5.5: Security Group and Firewall Rule Drift Detection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-1.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None directly, since Firewall/Routing Configuration Drift Detection and Alerting holds CM-6(1) |

## What Was Done

A nightly network-drift-segmentation job reads each spoke's network security group and each production cluster's network policies, read-only. The drift script compares them with the rules the baseline generates.

It fails on a rule nobody approved, a rule admitting more sources, destinations, ports, or protocols than approved, a deny or default-deny policy that is gone, or a spoke it could not read. Splunk raises a failed or missed run as it does for the firewall and fabric drift scan. Host firewalls stay with the configuration drift job under the STIGs.

Items to confirm on a live system:
- That the release runner's identity can read each spoke's network security group and each production cluster's network policies.
- The first nightly run, with no findings.

## Artifacts

| Artifact | Kind |
|---|---|
| [The segmentation drift script](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/segmentation_drift.py), with its test, and [its export](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/segmentation_export.py) | Real, in this repository |
| [The network drift template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/network-drift.gitlab-ci.yml), with its segmentation job, and [its detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/network-drift.yaml) | Real, in this repository |
| [The CMP](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan), Section 8 | Real, in this repository |
| The first nightly segmentation drift report | Notional |
