# DI-4.6.1: Platform/Application Baseline Drift Detection and Alerting

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-4.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-6(1) (partial) |

## What Was Done

The platform monitor checks every other managed service and every application's hosting against the platform baselines each hour, in all four areas. It reads Azure Policy's compliance states and Defender for Cloud CSPM's assessments, as the storage monitor does. It also reads one property no policy reports. That is each foundation model account's ContentLogging capability, which must read false while the abuse monitoring exemption holds.

A foundation model deployment reachable publicly or logging prompts is a critical finding, which goes to the on-call analyst at once. The AI services baseline's exemption had named this capability as its verification. The register check now requires the monitor to read it.

Items to confirm on a live system:
- The key import host's Azure sign-in holds Reader at the KESTREL management group and can run the three Resource Graph queries, owned by the Platform Team, by 2028-12-15.
- Resource Graph returns each Azure OpenAI account's capabilities as the properties query reads them, owned by the Platform Team with the ML Team, by 2028-12-15.

## Artifacts

| Artifact | Kind |
|---|---|
| [The configuration monitoring register](https://github.com/jessestarkey/Kestrel/blob/main/infra/drift/monitoring.yaml) | Real, in this repository |
| [The drift job](https://github.com/jessestarkey/Kestrel/blob/main/infra/drift/drift.py), [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/drift/test_drift.py), and [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/verify-configuration-drift.yml) | Real, in this repository |
| [The drift detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/configuration-drift.yaml) | Real, in this repository |
| [The platform baselines](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/platform-baselines.yaml) | Real, in this repository |
| [The properties query](https://github.com/jessestarkey/Kestrel/blob/main/infra/drift/queries/resource-properties.kql) | Real, in this repository |
| [CMP, Section 4](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan) | Real, in this repository |
| The hourly drift results, service desk requests, and dashboards in Splunk | Notional, would exist in a live system |

## How It Was Verified

- In the drift job's test, a foundation model account whose ContentLogging capability reads true is a critical finding.
- The register check passes, and its test rejects 21 broken registers, such as a class no monitor watches, storage watching encryption, and a deadline apart from CMP Section 6. One case expects the capability to read true.
