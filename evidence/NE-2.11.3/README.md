# NE-2.11.3: Unauthorized Command Blocking and Alerting

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-2.11](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Fleet Operations, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-7(17) (partial), SI-4(4) (partial) |

## What Was Done

A deny rule on C2 now refuses every command the allow rules did not admit, by name. That covers a command outside a station's role, a maintenance command outside the window, and the prohibited pair. A second deny rule refuses every control system application toward the IT/OT DMZ.

Three new detections raise what these rules do. The first raises every refused command at high severity, and the second raises each command under tuning. The third raises every fallback session, when the firewall passed launcher traffic without inspecting it. All three go to the new fleet operations watch, which the site's shift lead sees beside the Security Team's on-call analyst. Only operations can judge what a refused command means for a launch.

The conduit detection no longer raises the two deny rules, so one refusal is one finding. It now recognizes each command application, so a command seen outside C2 is still raised there. Every new detection is in the human-only list, so no playbook acts on a fleet finding.

Items to confirm on a live system:
- That the operations console shows the fleet operations watch at each site.

## Artifacts

| Artifact | Kind |
|---|---|
| [The command detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/ot-commands.yaml) and [the conduit detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/ot-conduits.yaml) | Real, in this repository |
| [The ground segment root](https://github.com/jessestarkey/Kestrel/tree/main/infra/network/ground-segment), with its tests | Real, in this repository |
| [Routing](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/routing.yaml) and [automation](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/automation.yaml) | Real, in this repository |
| The first refused command on the spares bench | Notional, would exist in a live system |

## How It Was Verified

- The command check confirms the detections name every deny, tuning, and fallback rule the root builds, and that the file is human-only.
- The OpenTofu tests confirm the deny rule names every command, and no allow rule carries a maintenance or prohibited command.
- The automation and render checks confirm no SOAR action is rendered for the new detections.
