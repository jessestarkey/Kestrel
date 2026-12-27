# GV-5.10.1: Continuous Monitoring Data Feed into Authorization Posture

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [GV-5.10](https://github.com/jessestarkey/Kestrel/issues/1488) |
| Issue | [#1489](https://github.com/jessestarkey/Kestrel/issues/1489) |
| Performed by | Security Team (ISSM) |
| Approved by | Configuration Control Board, [CCB-2027-167](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CA-6 (partial) |

## What Was Done

The quarterly status report drew its figures by hand from several records. An authorization posture now answers whether each condition and each control the decision rested on still holds, from what continuous monitoring already produces. For each condition, it shows the POA&M item the condition rests on, the next milestone, and the margin to the condition's due date. A condition whose item is delayed or finishes late is at risk.

For each control KESTREL implements, the posture reads the SCTM, the POA&M, the risk register, the compliance findings, and the evidence records. It flags a control with an open POA&M item, an open risk above tolerance, or no evidence record. On the 2028-12-31 clock it shows conditions C2 and C3 at risk, since both items are delayed, and 28 of 368 controls touching the basis. The ISSM reads the same rows in a Splunk dashboard limited to the Security Team and the CSSP.

## Artifacts

| Artifact | Kind |
|---|---|
| [The posture builder and check](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/posture.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/test_posture.py) | Real, in this repository |
| [The authorization posture dashboard](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/dashboards/authorization-posture.yaml) | Real, in this repository |
| [The Ongoing Authorization page](https://github.com/jessestarkey/Kestrel/wiki/Ongoing-Authorization), Section 3 | Real, in this repository |
| The dashboard as the ISSM reads it in Splunk | Notional |

## How It Was Verified

The check confirms the page matches the posture and that the dashboard reads both lookups and is limited to named readers. Its test confirms the margin and the standing for a late, an on-time, and a delayed item. It also rejects six broken records, among them a condition resting on an item the POA&M lacks and a delayed condition shown on track. The Splunk render check confirms the new lookups match their source.
