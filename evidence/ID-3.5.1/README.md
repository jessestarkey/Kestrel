# ID-3.5.1: Agentless Scanning

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-3.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-5(7) (partial) |

## What Was Done

A register, `infra/gitlab/secret-detection/surfaces.yaml`, now lists every place a secret could be exposed and what scans it. For this activity, those are source code, repositories, and configuration. Repositories keep the four scans of AP-2.4, and the daily CI variable audit covers pipeline configuration. Neither needs an agent.

Machines and cloud deployments were the gap. Every spoke and the hub now turn on Defender for Cloud CSPM with agentless machine scanning, which reads each virtual machine's disk from a snapshot for plaintext secrets. Continuous export now sends Defender's recommendations to the security workspace as well as its alerts. A new Splunk query reads the unhealthy secrets recommendations, and a detection raises each one as high. The same CSPM plan supplies the assessments the configuration drift job reads.

Items to confirm on a live system:
- Defender CSPM's agentless machine scanning and sensitive data discovery are available in Azure Government, and continuous export carries their secrets recommendations, owned by the Security Team, by 2028-12-15.

## Artifacts

| Artifact | Kind |
|---|---|
| [The secret exposure register](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/secret-detection/surfaces.yaml) | Real, in this repository |
| [The register check](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/check_secret_surfaces.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/test_check_secret_surfaces.py) | Real, in this repository |
| [The spoke](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/spoke/defender.tf) and [hub](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/hub/defender.tf) Defender settings | Real, in this repository |
| [The secret exposure detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/secret-exposure.yaml) | Real, in this repository |
| [AMP, Section 3](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan) | Real, in this repository |
| Defender's secrets findings in Splunk | Notional, would exist in a live system |

## How It Was Verified

- The OpenTofu tests for the hub and every spoke's values pass, including new assertions that Defender CSPM runs both extensions and exports its recommendations.
- The register check passes, and its test rejects 10 broken registers, such as a surface under the wrong activity.
- The Splunk render and its check pass with the new source, the cluster runtime query, and the detections.
