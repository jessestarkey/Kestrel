# RS-2.1.1: Automated Incident Ticket Creation from Correlated Detection Alerts

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RS-2.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-5 (full), IR-5(1) (full), in part |

## What Was Done

The Splunk SOAR triage playbooks built for DE-3.1.4 now open incident records as well as triage requests. A new declare action opens a record in Jira Service Management's Security Incidents queue when a finding meets any declaration criterion. It runs under the same IRP Section 5 row as enrichment and ticketing, since it changes no system.

The criteria are a critical finding, or a high one on a mission-critical or mission-essential asset. They also cover findings from two detections on one entity, a technique in a recent CSSP advisory, a Defender finding with a runbook, and an adjudicated network or OT anomaly.

The record opens with the source findings, their entities, and the discovered time, the earliest finding's time, which starts the reporting clocks. The on-call analyst confirms and declares the incident, or closes the record with a reason.

Items to confirm on a live system:
- The Security Incidents queue's request type and its discovered and confirmed fields in Jira Service Management, owned by the Security Team, at the first declared incident.

## Artifacts

| Artifact | Kind |
|---|---|
| [The automation register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/automation.yaml), with the declare action and the incidents block | Real, in this repository |
| [The automation check](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/check_automation.py) and its test | Real, in this repository |
| [IRP Section 2](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan), Declaring an incident | Real, in this repository |
| Incident records opened by the playbooks | Notional, would exist in a live system |

## How It Was Verified

- The automation check confirms the declare action runs under the unattended row, the urgent playbook declares, every declaring playbook enriches first, and the record carries its discovered time.
- Its test rejects a record declared before enrichment, critical findings never declared, and a record without its discovered time.
