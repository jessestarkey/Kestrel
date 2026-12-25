# DE-1.4.1: Hunt Hypothesis Development and Prioritization

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-12-31, on the demo clock |
| Story | [DE-1.4](https://github.com/jessestarkey/Kestrel/issues/1101) |
| Issue | [#1102](https://github.com/jessestarkey/Kestrel/issues/1102) |
| Performed by | Security Team, with the threat intelligence analyst and the CSSP |
| Approved by | Configuration Control Board, [CCB-2027-192](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-10 (partial) |

## What Was Done

The hunt register now holds a ranked backlog of eight hypotheses. Each one states what an adversary would have had to do in KESTREL's architecture, the telemetry that would show it, and the result that would refute it. Every hypothesis is drawn from a tracked actor or campaign in the threat landscape register, a coverage gap, or a threat model, so none is open-ended browsing.

The backlog is ranked by two scores. First, consequence is scored on the Risk Management Program Charter's 1 to 5 impact scale. Second, miss is the confidence that today's rules would miss the technique, and it starts from the coverage statement. An uncovered or unlisted technique scores 4 or 5, a partial one 3 or 4, and a covered one 1 or 2. Priority is their product, and the backlog is listed in that order.

Three hypotheses lead at a priority of 20. They cover agent steering through planted report text, instance metadata token theft from a pod, and a pivot from the IT/OT DMZ to a ground control station. The ground segment hypothesis waits, since its sources wait on the fleet's integration, and the check accepts a skipped hypothesis only for that reason. Ground segment hypotheses may name only the passive sensor and firewall sources. CMP Section 11 describes the backlog and the ranking.

## Artifacts

| Artifact | Kind |
|---|---|
| [The hunt register](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/hunts.yaml), hypotheses, with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/check_hunts.py) and its test | Real, in this repository |
| [CMP Section 11](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#11-traffic-inspection-tuning), threat hunting | Real, in this repository |
| The hypotheses' scores | Notional |

## How It Was Verified

- `check_hunts.py` rules (2) and (3) fail on a hypothesis with no refutation or one drawn from an untracked actor. They fail on a source or table that does not exist, or a ground segment hypothesis on an active source.
- They also fail on a miss score outside its coverage band, a priority that is not the product, a backlog out of rank order, and a higher hypothesis skipped while its telemetry is collected.
- Its test proves each of those cases is rejected.
