# RS-3.1.3: Automated Response Action Approval Workflow

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RS-3.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-4(1) (partial) |

## What Was Done

Every automated response action is now classified before any playbook can take it. The class follows IRP Section 5's table and depends on the target's asset class and consequence, not the action's name. An action that changes nothing runs unattended, isolation outside production runs unattended, and every high-class action waits for approval. A prohibited asset is refused, and responders use the manual containment the containment register names.

An approval request carries the incident record, the action, its target, and the target's containment disposition. The on-call ISSO or the ISSM decides within 15 minutes for severity 1 and within 1 hour otherwise. The decision is recorded before the action runs, and an undecided action stays held. The CSSP may run a playbook on its own authority when an incident cannot wait. That run pages the Security Team through the severity 1 route, and the team reviews it by the next business day.

A new detection raises a CSSP run left unreviewed after a day. A second raises a high-class step that ran without approval outside a CSSP run.

## Artifacts

| Artifact | Kind |
|---|---|
| [The playbook register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/playbooks.yaml), approval section | Real, in this repository |
| [The playbook detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/soar-playbooks.yaml) | Real, in this repository |
| [IRP Section 5](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#5-containment-authorities) | Real, in this repository |

## How It Was Verified

- The playbook check confirms each IRP Section 5 row's disruption maps to the class that runs it the same way, and the deadlines and timeout match IRP Section 5. It also confirms the CSSP review detection exists.
- Its test rejects a high class that runs unattended, a slower severity 1 approval, an undecided action that runs anyway, and a CSSP review with no detection.
