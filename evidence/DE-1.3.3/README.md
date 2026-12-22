# DE-1.3.3: Custom XDR/Platform-Native Detection Rule Creation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DE-1.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

The Security Team wrote custom rules for the gaps its inputs named, in the same YAML store as every other rule. The correlation register lists ten, each with its input and the ATT&CK techniques it covers. The inputs are a threat model, a coverage gap, a hunt, or an emulation.

The new rules cover legacy authentication and device code attempts, NTLM by tiered administrators, password spray, Entra ID Protection risk, and multi-signal account compromise. They also cover cloud role assignments, application and federated credentials, key listing, and cross-tenant changes made outside the pipeline. Each rule reaches Enterprise Security only through the detection pipeline.

## Artifacts

| Artifact | Kind |
|---|---|
| [The correlation register](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/correlation.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/check_correlation.py), with its test | Real, in this repository |
| [The identity sign-in detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/identity-signins.yaml) and [cloud identity detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/identity-cloud.yaml) | Real, in this repository |
| [CMP Section 11](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#11-traffic-inspection-tuning) | Real, in this repository |

## How It Was Verified

- The check confirms every custom rule exists, names an input, and names only techniques the coverage statement lists.
- The automation check confirms every rendered detection has its playbook action.
