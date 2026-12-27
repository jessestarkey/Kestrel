# DE-1.1.5: Detection Coverage/MITRE ATT&CK Mapping Visualization Dashboard

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [DE-1.1](https://github.com/jessestarkey/Kestrel/issues/1083) |
| Issue | [#1088](https://github.com/jessestarkey/Kestrel/issues/1088) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-2027-174](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

The KESTREL Detection Coverage dashboard in Splunk now renders the coverage statement against MITRE ATT&CK, ATT&CK for ICS, and MITRE ATLAS. The renderer builds its lookup from the statement itself, so the two cannot differ.

The view has four parts. First, a chart counts techniques by framework and status. Second, two single values count the techniques demonstrated by emulation and the gaps past their due date. Third, a table lists every technique with what detects it, whether that is asserted or demonstrated, and the emulation record behind it. Fourth, a table lists the open gaps by owner, closure, and due date.

No technique is demonstrated yet, since Adversary Emulation and Detection Validation starts in Phase 4. The view therefore shows every entry as asserted until a run files its record.

## Artifacts

| Artifact | Kind |
|---|---|
| [The coverage dashboard](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/dashboards/detection-coverage.yaml) and its lookup builder in [`views.py`](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/views.py) | Real, in this repository |
| [The coverage check](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/check_coverage.py), dashboard rule, with its test | Real, in this repository |
| [CMP Section 11](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#11-traffic-inspection-tuning), detection coverage view | Real, in this repository |

## How It Was Verified

- The coverage check confirms every panel reads the coverage lookup, and that the view shows status, detections, basis, emulation record, gap, owner, and due date.
- Its test proves a panel reading another source, and a view hiding the emulation record, are both rejected.
- The view check confirms the lookup is defined in the detections app.
