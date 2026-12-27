# DE-1.6.1: Behavioral Baseline Profiling

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [DE-1.6](https://github.com/jessestarkey/Kestrel/issues/1109) |
| Issue | [#1110](https://github.com/jessestarkey/Kestrel/issues/1110) |
| Performed by | Security Team, with the PSO |
| Approved by | Configuration Control Board, [CCB-2027-174](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-2(12) (partial), PM-12 (partial) |

## What Was Done

Splunk Enterprise Security now profiles every person account and every non-person entity. The PSO, program counsel, and the privacy officer approved the population, the features, the retention, and who may see a score before profiling started.

- **Population.** Every category the directory report writes is in scope, so analysts, administrators, data scientists, developers, and partner accounts need no list of their own. Pipeline, workload, and agent identities come from the identity lookup the renderer builds. Break-glass accounts are left to Emergency Access, which watches every use.
- **Features.** A nightly report records each principal's authentications, destinations, sources, active hours, and refused data lake reads. A second rebuilds each profile with its peer group's average.
- **Window.** Profiles keep 120 days, so a quarter's close is part of normal behavior. A principal with under 30 days of history is scored against its peers only.

Items to confirm on a live system:
- That the Authentication data model's accelerated summaries hold the 120 days the profile reads.

## Artifacts

| Artifact | Kind |
|---|---|
| [The behavior register](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/behavior.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/check_behavior.py), with its test | Real, in this repository |
| [The behavior reports](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/reports/behavior.yaml), features and profiles | Real, in this repository |
| [The monitoring scope delivery](https://github.com/jessestarkey/Kestrel/blob/main/evidence/DE/DE-1/DE-1.6/DE-1.6.1/delivery-pso-monitoring-scope.md) | Notional, a record of an outside delivery |
| [CMP Section 11](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#11-traffic-inspection-tuning), behavior analytics | Real, in this repository |

## How It Was Verified

- The check confirms all three parties approved, each with a filed record, and that the person population matches the categories the directory report writes.
- It confirms the features report keeps the register's window, and the scoring report holds a short history to its peers.
- Its test proves eighteen broken registers are rejected, including a missing approver, a window under a quarter, and a category left out without a watcher.
