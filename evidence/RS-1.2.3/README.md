# RS-1.2.3: AI Incident Escalation Path and Model Owner Accountability

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RS-1.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (ISSM) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-4(11) (full) |

## What Was Done

The response team now has a named route for AI incidents. The ML Team, through the ML lead, is the model owner, accountable for any model implicated in an incident. The team that sponsors the use case decides whether it keeps running.

An AI incident of severity 1 or 2 goes to the AI/ML Governance Review Board within one business day. The board decides whether the use case continues, whether its certification stands, and whether the model is retrained, narrowed, or retired, since those are not the incident lead's decisions.

The register records the external reporting an AI incident can add. A model output exposing personal information triggers the privacy office obligation, and one reaching a partner outside its release terms triggers the partner obligation. A provider's report of a compromised foundation model deployment triggers the vendor obligation. The check requires each to name an obligation in the reporting register, so an AI incident never carries a reporting duty of its own.

## Artifacts

| Artifact | Kind |
|---|---|
| [The response team register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/team.yaml), AI escalation section | Real, in this repository |
| [The reporting register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/reporting.yaml) | Real, in this repository |
| [IRP Section 1](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#1-team-structure-authorities-and-resourcing) | Real, in this repository |

## How It Was Verified

- The team check confirms the board threshold is a severity the model defines, IRP Section 1 states the same threshold and time, and each AI trigger names a reporting obligation.
- Its test rejects a threshold the IRP does not state and a trigger with no obligation.
