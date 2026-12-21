# DE-1.1.2: Detection Capability Review

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DE-1.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4 (partial) |

## What Was Done

KESTREL now has a standing statement of detection coverage against the techniques its own threat models name. The list is derived, not chosen. It holds every MITRE ATT&CK, ATT&CK for ICS, and MITRE ATLAS technique cited by an engine rule that raised a finding in a design gate snapshot, which today gives 70 techniques.

Each technique is covered, partially covered, or uncovered, and names the native services and Splunk detections that raise it. The first statement counts 15 covered, 25 partial, and 30 uncovered. Most uncovered techniques are ATLAS prompt, agent, and retrieval techniques, which wait for the Phase 3 AI rules and for Defender for AI Services. Every entry is asserted from documentation and detection logic, since adversary emulation does not start until Phase 4. An entry becomes demonstrated only when it names an emulation record.

The Security Team reviews the statement each quarter, a tighter cadence than the SADD's semi-annual one, as the design intent sets. Each review records its counts, and the check fails when they no longer match the list or the latest review is more than 100 days old.

## Artifacts

| Artifact | Kind |
|---|---|
| [The coverage statement](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/coverage.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/check_coverage.py) and its test | Real, in this repository |
| [CMP Section 11, detection coverage review](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#11-traffic-inspection-tuning) | Real, in this repository |
| Each quarterly review's notes | Notional, would exist in a live system |

## How It Was Verified

- The coverage check derives the techniques from the gate snapshots and the rule reference, and confirms every one is listed against detections and services that exist. It also confirms the latest review's counts match the list.
- Its test rejects eleven broken copies, among them a missing technique, a detection that does not exist, an unsupported demonstrated claim, and a stale review. It accepts a review dated a month before the clock.
