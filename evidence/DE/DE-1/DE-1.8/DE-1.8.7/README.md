# DE-1.8.7: Identity Security Posture Scoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-09-24, on the demo clock |
| Story | [DE-1.8](https://github.com/jessestarkey/Kestrel/issues/1117) |
| Issue | [#1124](https://github.com/jessestarkey/Kestrel/issues/1124) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-2027-189](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

On the first of each month a Splunk report scores the identity estate for the month just ended. It measures five components: multifactor coverage, the privileged account count, stale and orphaned accounts, legacy authentication use, and standing entitlements. Each is scored from 0 to 100 between a worst and a target value, and weighted into one total. The `posture_score` block of the identity threat detection register sets the weights and values, which are Notional, and names the Identity outcome that remediates each component.

The report appends each month's rows to a history lookup, and a rerun for the same month replaces its rows. The identity posture dashboard's first row shows the total's trend and each component's change from the month before. The score enforces nothing. The Security Team raises a falling component with its owning outcome's team at the monthly ConMon review. AMP Section 7 sets the procedure.

## Artifacts

| Artifact | Kind |
|---|---|
| [The posture score block](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/identity-events.yaml) | Real, in this repository |
| [The monthly report](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/reports/identity.yaml) and [the identity posture dashboard](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/dashboards/identity-posture.yaml) | Real, in this repository |
| [The identity detection check](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/check_identity_detection.py), rule (8), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/test_check_identity_detection.py) | Real, in this repository |
| [AMP Section 7](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#7-session-and-risk-based-access) | Real, in this repository |
| The first month's score and its review | Notional |

## How It Was Verified

- `check_identity_detection.py` rule (8) fails a missing component, an owner outside the Identity outcomes, weights that do not sum to 100, a target equal to its worst value, and a cadence other than monthly. It also fails a report that does not exist and a history nothing writes. Its test rejects seven such broken copies.
- `render.py --check` confirms the components lookup and the dashboard match the YAML, and `check_views.py` confirms the dashboard reads the history.
- The AuthenticationRequirement values, the legacy client names, and the Entra ID role operation name are confirmed against the first live records.
