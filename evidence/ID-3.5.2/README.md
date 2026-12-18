# ID-3.5.2: Secrets Exposure Monitoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-3.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4 (partial) |

## What Was Done

The surfaces where secrets leak by accident are now scanned. A daily sweep in the governance schedule reads every CI/CD job log, service desk ticket, and Confluence page changed in the last 26 hours. It runs Gitleaks over them with KESTREL's rules and redaction, then keeps only each finding's rule, place, line, and fingerprint, so no report holds a value. Any finding fails the job, and Splunk raises it as high, with a second detection for a missed run.

The container hardening scan now runs Trivy's secret scanner over every layer of each image and fails on a finding, so the image is never signed. Defender's sensitive data discovery samples cloud storage for credentials. KESTREL runs no chat tool, which the register records. The sweep reads tickets and pages with two new read-only tokens, registered in the credential and secrets registers and granted only to the Platform Team's runner. AMP Section 3 now describes the scanning.

Items to confirm on a live system:
- Defender CSPM's agentless machine scanning and sensitive data discovery are available in Azure Government, and continuous export carries their secrets recommendations, owned by the Security Team, by 2028-12-15.
- The sweep account's Jira and Confluence tokens are issued read-only and stored in Platform Prod's vault, owned by the Platform Team, by 2028-12-15.
- The next build-base image carries Gitleaks at the pinned version and digest, owned by the Platform Team, by 2028-12-15.

## Artifacts

| Artifact | Kind |
|---|---|
| [The secret exposure register](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/secret-detection/surfaces.yaml) | Real, in this repository |
| [The sweep](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/secret_sweep.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_secret_sweep.py) | Real, in this repository |
| [The governance scans template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/governance-scans.gitlab-ci.yml) and [the container hardening template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/container-hardening.gitlab-ci.yml) | Real, in this repository |
| [The secret exposure detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/secret-exposure.yaml) | Real, in this repository |
| [The register check](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/check_secret_surfaces.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/test_check_secret_surfaces.py) | Real, in this repository |
| [AMP, Section 3](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan) | Real, in this repository |
| Each day's sweep report | Notional, would exist in a live system |

## How It Was Verified

- The sweep's test stages notional logs, a ticket, and a page, and confirms no finding carries the value even when Gitleaks was not told to redact.
- The credential, secrets, and workload checks pass with the two new tokens, and the hardening check passes with the added scan.
- The register check passes, and its test rejects a kept field that could carry the value.
