# RS-2.3.1: Evidence Collection Automation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [RS-2.3](https://github.com/jessestarkey/Kestrel/issues/1239) |
| Issue | [#1240](https://github.com/jessestarkey/Kestrel/issues/1240) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-2027-166](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

Evidence is now collected at declaration and before any containment step. The collection register sets each host class's captures in volatility order: memory, volatile state, the investigation package, disk snapshots, then logs. A planner sends each target to the playbook, the Tier 0 administrators, or Fleet Operations.

Two signed library scripts record processes, connections, and sessions without changing the host. The playbook uses a new collection identity, so the isolation identity never gains live response. Host isolation now runs version 2 of its playbook, which collects first, and a check fails any playbook that contains a host before collecting.

Items to confirm on a live system:
- That the memory tools, WinPmem and AVML, are built, signed, and uploaded to the live response library.
- That live response and investigation package collection work through the API in the US Government tenant, which the documentation does not state.
- The size of a memory image that getfile retrieves in one session.

## Artifacts

| Artifact | Kind |
|---|---|
| [The collection register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/collection.yaml), [its planner](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/collect.py), and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/check_collection.py), with its test | Real, in this repository |
| [The volatile state scripts](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/response-scripts/kestrel-collect-volatile.sh), for RHEL and Windows | Real, in this repository |
| [The playbook register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/playbooks.yaml), the evidence-collect action and its identity | Real, in this repository |
| [IRP Section 4](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#4-evidence-handling-and-legal-and-compliance-requirements), collection | Real, in this repository |
| The collection identity and the memory tools in the live tenant | Notional, would exist in a live system |

## How It Was Verified

- The collection check passes, and its test rejects 16 broken inputs and plans 8 targets to the right collector.
- The playbook check, the endpoint response check, and the account containment check pass with the new identity.
