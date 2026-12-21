# RS-1.2.2: Develop Team Training

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RS-1.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (ISSM) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-2 (full), IR-2(1) (full), IR-2(2) (full) |

## What Was Done

Every responder now takes role-specific response training before joining a rotation, and again each year. The team register defines four modules. They are leading an incident, triage and investigation on call, AI incidents, and fleet incidents, and every responder role has at least one.

Each module runs as a simulated incident in the exercise environment, which is the Platform Dev/Test spoke and the KESTREL Non-Production device group. Splunk SOAR labels exercise containers kestrel_exercise, and an exercise page reaches only the trainee, never a live rotation. The fleet module runs only by discussion and on the simulator.

The modules are delivered through the existing Security Roles at KESTREL curriculum, whose content now names them. That curriculum gates the security-analyst bundle and suspends a lapsed person's accounts, so no new enforcement path was needed.

Each module records the runbooks it uses and the IRP version it was aligned with. The check fails a module older than any of its runbooks, so revising a runbook forces its training to be revised. A change to a severity, a deadline, or what responders approve also revises the modules.

Items to confirm on a live system:
- That the first delivery of each module is recorded in the Training Completion request type before its trainee joins a rotation.

## Artifacts

| Artifact | Kind |
|---|---|
| [The response team register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/team.yaml), training section | Real, in this repository |
| [The training register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/training.yaml), Security Roles at KESTREL curriculum | Real, in this repository |
| [IRP Section 1](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#1-team-structure-authorities-and-resourcing) | Real, in this repository |
| The module material and its exercise containers in Splunk SOAR | Notional, would exist in a live system |

## How It Was Verified

- The team check confirms the curriculum applies to the security-analyst bundle before the role and each year, every role has a module, and no module is older than its runbooks.
- Its test rejects a module behind its runbook, a module naming a missing runbook, a role no module trains, exercise pages reaching a live rotation, and training repeated every two years.
- The training check still passes with the curriculum's content extended.
