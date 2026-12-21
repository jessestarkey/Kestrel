# ID-2.6.1: Session Risk Scoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-2.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-12 (partial), IA-10 (partial) |

## What Was Done

The session register now names each risk signal AMP Section 7 lists and the detections that carry it. Impossible and atypical travel, unfamiliar sign-in properties, and token anomalies come from Entra ID Protection. Access to another team's data comes from KESTREL's own data lake detection, which raises the user's risk once the Security Team confirms the compromise.

Entra ID Protection rates the sign-in at every token request, so each session is rescored within the one-hour access token lifetime. A new Splunk detection shows the Security Team every user rated medium risk, since the step-up already ran. Verified against Microsoft Learn: each detection's name, whether it is real-time or offline, and which raise sign-in or user risk.

Items to confirm on a live system:
- That the tenant licenses the detections needing Defender for Cloud Apps or E5, such as Attacker in the Middle, confirmed by the Tier 0 administrators by 2029-02-28.

## Artifacts

| Artifact | Kind |
|---|---|
| [The session register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/sessions.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_sessions.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_sessions.py) | Real, in this repository |
| [The continuous authentication detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/continuous-authentication.yaml) | Real, in this repository |
| [The AMP](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#7-session-and-risk-based-access), Section 7 | Real, in this repository |

## How It Was Verified

- The session check fails if a signal is one the AMP does not name, a Splunk signal has no detection, or rescoring is slower than the token lifetime. Its test rejects each case.
