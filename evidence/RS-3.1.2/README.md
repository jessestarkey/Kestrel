# RS-3.1.2: SOAR-to-SIEM/Ticketing Integration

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

The containment playbooks now take their trigger from Enterprise Security and write every action back to the incident record. A playbook starts from the incident's SOAR container, which a correlated finding raised through the Send to SOAR action, so it runs on the server the triage playbooks use.

Every step writes an internal comment on the Jira Service Management record the container carries. That includes a step that waited or was refused. The comment names the playbook and its version, the step, the action and its class, the target, who ran it, the decision and approver, and the result with its times. An automated containment can be reconstructed from the record alone, rather than looking like an outage of unknown cause.

Each step also writes a soar_step event to the app index. A new detection raises a high-class step that ran with no approval recorded.

## Artifacts

| Artifact | Kind |
|---|---|
| [The playbook register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/playbooks.yaml), write-back and trigger sections | Real, in this repository |
| [The playbook detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/soar-playbooks.yaml) | Real, in this repository |
| [IRP Section 5](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#5-containment-authorities), the playbooks | Real, in this repository |
| The Splunk SOAR Jira app's asset and its service desk account | Notional, would exist in a live system |

## How It Was Verified

- The playbook check confirms the write-back records the approver, decision, and result for every step, refused ones included, and the playbooks run on the server automation.yaml sends findings to.
- Its test rejects a write-back without its approver.
- The Splunk render and its checks pass with the two detections.
