# AI-7.1.1: Scheduled Retraining Pipeline Vulnerability Assessment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [AI-7.1](https://github.com/jessestarkey/Kestrel/issues/863) |
| Issue | [#864](https://github.com/jessestarkey/Kestrel/issues/864) |
| Performed by | ML Team, on Platform Team tooling |
| Approved by | Configuration Control Board, [CCB-2027-164](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-5 (partial) |

## What Was Done

The [retraining register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/retraining.yaml) lists ten components a retraining cycle depends on, across the six roles the design names. Four are not KESTREL's code: the managed workspace, its node image, its scheduler, and the Artifactory and lakeFS images.

Each component names how it is assessed. Xray scans the images by digest, ACAS covers the ML runner's nodes, and the ML Team reviews the provider's advisories for the managed components.

On the first of each month the `retraining-scan` job reads the month's results. It fails when any component has no result, a result comes from the wrong scanner, or a result names an unlisted component. Each finding becomes a ticket record labeled with its component, so the VPMP tiering job sets its deadline.

Items to confirm on a live system:
- That the service desk imports the job's ticket file into the VULN project with the component labels, through a token the ML runner does not hold today. Until then the ML Team lead files the month's tickets.

## Artifacts

| Artifact | Kind |
|---|---|
| [The retraining register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/retraining.yaml), assessment | Real, in this repository |
| [The scan script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/retraining_scan.py) and [the retraining template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/retraining.gitlab-ci.yml) | Real, in this repository |
| [The detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/retraining-pipeline.yaml), a missed monthly assessment | Real, in this repository |
| [VPMP Section 1](https://github.com/jessestarkey/Kestrel/wiki/Vulnerability-and-Patch-Management-Plan#1-remediation-timeframes-by-asset-class), AI retraining pipeline | Real, in this repository |
| Monthly scan results | Notional, from the first fielded model |

## How It Was Verified

- [check_retraining.py](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_retraining.py) confirms every role has a component, each scanner is valid, each provider is an inherited provider, and the cadence is monthly.
- The script test fails a missing, stale, or mis-scanned component and files a finding with its labels.
