# DI-2.2.5: Emergency Change Process

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-14, on the demo clock |
| Story | [DI-2.2](https://github.com/jessestarkey/Kestrel/issues/204) |
| Issue | [#209](https://github.com/jessestarkey/Kestrel/issues/209) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board |
| Controls supported | CM-3 (partial) |

## What Was Done

An emergency change now has its own record type. Only the incident lead or the Platform Team lead may declare one. Its record names who declared it, the CyberArk or PIM session used, and its SIA record, and it cannot close until the Configuration Control Board has reviewed it, on a two business day clock.

Every PIM activation now asks for a ticket number, and a Splunk detection flags one citing neither a change record nor an incident record. Jira Service Management's records do not reach Splunk, so the detection checks the citation's form, not that the record exists.

## Artifacts

| Artifact | Kind |
|---|---|
| [The change record definition](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/change.yaml) | Real, in this repository |
| [The privileged access policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/privileged.yaml) | Real, in this repository |
| [The change control detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/change-control.yaml) | Real, in this repository |
| [CMP version 0.20](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#2-change-management), Section 2 | Real, in this repository |
| The emergency workflow and its review clock in Jira Service Management | Notional, would exist in a live system |

## How It Was Verified

- The change record check fails if anyone else may declare an emergency, if the review takes longer than two business days, or if an emergency can close without review.
- The privileged access check fails if an activation stops asking for a ticket number.
- The detection's field names are confirmed against the first activations the export delivers.
- [The change record check](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/check_change.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/test_check_change.py) run in the Validate infrastructure workflow.
