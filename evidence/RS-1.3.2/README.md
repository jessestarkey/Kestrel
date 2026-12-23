# RS-1.3.2: Functional Incident Response Exercise Execution

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [RS-1.3](https://github.com/jessestarkey/Kestrel/issues/1210) |
| Issue | [#1212](https://github.com/jessestarkey/Kestrel/issues/1212) |
| Performed by | Marcus Oyelaran, ISSM, with the response team |
| Approved by | [CCB-2027-175](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-3 (full), IR-3(2) (full) |

## What Was Done

The yearly functional exercise is now a section of the exercise register. Responders run a scenario with the real tools in the exercise environment, never in production: Splunk Enterprise Security, SOAR, Jira Service Management, the paging service, Defender XDR, and Veeam. The contingency roster's recovery coordinator, restore team, fallback authority, and fleet operations authority are seated in every cycle, so the exercise crosses from the IRP into the Contingency Plan.

The first packet, SP-FX-01, has a stolen workload identity read a spoke Key Vault and delete a mission application's database during a simulated sortie. Its injects are seeded in the exercise environment, and the responders run the identity suspension and vault playbooks there. Each cycle must cross four handoffs: the clean-state gate into a restore, the AO report from the template, a CSSP assistance request, and the decision to run the fleet station-only on the simulator.

The first cycle, FX-2029-1, was held in the exercise environment on a date still to be recorded. It produced three improvement items, each owned and due by 31 August 2029. They cover a handoff the IRP's Section 5 left unclear, a paging gap, and a fleet step the Contingency Plan omitted.

## Artifacts

| Artifact | Kind |
|---|---|
| [The exercise register, functional section](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/exercises.yaml) | Real, in this repository |
| [The improvement register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/improvements.yaml) | Real, in this repository |
| [IRP Section 7, The functional exercise](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#7-response-performance-metrics-and-continuous-improvement) | Real, in this repository |
| The FX-2029-1 exercise record, with the seeded injects and the responders' tool records | Notional |

## How It Was Verified

- [The improvement check](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/check_improvement.py) fails when the functional exercise runs outside the exercise environment, uses a tool the SIP does not select, or leaves a contingency roster role out. It also fails when a scenario crosses no handoff into the Contingency Plan, or when a packet names a detection, runbook, or playbook that does not exist. A year with a tabletop and no functional cycle fails too. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/test_check_improvement.py) breaks each rule.
- Each improvement item from the cycle names its exercise, an owner the response team lists, and a due date, and the check holds each to them.
