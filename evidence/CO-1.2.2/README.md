# CO-1.2.2: Compliance Drift Detection and Alerting

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [CO-1.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Security Team for results |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CA-7(6) (partial) |

## What Was Done

Each incoming evaluation is compared with the asset's last recorded state for that baseline. Two transitions alert the asset's owning team: a rule that passed and now fails, and a newly covered rule that fails on its first evaluation. A rule that keeps failing raises nothing new, so long-accepted deviations do not bury the one that changed. A fixed rule raises a resolved event, and an older or repeated result changes nothing.

Fleet drift alerts the owner with `automated_correction` false, and nothing corrects it outside a maintenance window. Two Splunk detections carry the events, Compliance rule newly failing and Compliance result stale, each routed to the asset owners' queue.

## Artifacts

| Artifact | Kind |
|---|---|
| [The status job](https://github.com/jessestarkey/Kestrel/blob/main/infra/compliance/status.py), [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/compliance/test_status.py), and [the policy state query](https://github.com/jessestarkey/Kestrel/blob/main/infra/compliance/queries/policy-compliance.kql) | Real, in this repository |
| [The detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/compliance-status.yaml), rendered into the detections app | Real, in this repository |
| The owners' service desk requests | Notional, would exist in a live system |

## How It Was Verified

- The status test builds a second checklist from the real one, with one passing rule now open and one open rule now passing. Only the regressed rule alerts, as passed-now-fails, and the fixed rule resolves. A repeated result raises nothing.
- It also confirms a policy that passed and now fails alerts its owner, an exempt state is not evaluated, and a fleet failure alerts with no automated correction.
- `render.py --check` and the Splunk check pass with the two detections.
