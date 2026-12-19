# CO-1.2.1: Technical Control Compliance Status Aggregation and Scheduling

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

KESTREL now has one compliance status store across its evaluated surfaces.

- **The schedule.** Four surfaces, cloud, containers, hosts, and fleet, each run under a row of the ConMon's monitoring frequency table and repeat its frequency. Each names its tool, its baseline, the machine-readable format it leaves, and the window after which an asset reads stale.
- **The store.** `status.py` reads Azure Policy states, compliant and not, through a new Resource Graph query, and the STIG checklists the ISSOs accepted in STIG Manager. It also reads OpenSCAP ARF, kube-bench JSON, and fleet results entered by hand. It keys each result to the asset and the baseline it was checked against.
- **Staleness.** Every inventory asset is expected on each surface that covers it. One with no result inside the window raises a stale event to the surface's owner, so a scanner that stopped covering a subnet cannot produce a clean view. The fleet, checked only in maintenance windows, is not judged by the clock.
- **The job.** The configuration drift playbook runs the status job as its last step each hour. A new Splunk source class carries its events, and ConMon Sections 2 and 4 describe it.

## Artifacts

| Artifact | Kind |
|---|---|
| [The compliance monitoring schedule](https://github.com/jessestarkey/Kestrel/blob/main/infra/compliance/schedule.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/compliance/check.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/compliance/test_check.py) | Real, in this repository |
| [The status job](https://github.com/jessestarkey/Kestrel/blob/main/infra/compliance/status.py), [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/compliance/test_status.py), and [the policy state query](https://github.com/jessestarkey/Kestrel/blob/main/infra/compliance/queries/policy-compliance.kql) | Real, in this repository |
| [The playbook step](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/verify-configuration-drift.yml) and [the Splunk source class](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml) | Real, in this repository |
| [ConMon, Sections 2 and 4](https://github.com/jessestarkey/Kestrel/wiki/Continuous-Monitoring-Plan) | Real, in this repository |
| The live store and the hourly result file | Notional, would exist in a live system |

## How It Was Verified

- The status test reads the real ARF and checklist from the DI-3.1.2 trial. It finds the ARF's four failed rules and keys the checklist to `RHEL_9_STIG V2R10`. It flags an inventory host with no result as stale and leaves the fleet unjudged.
- The schedule check fails when a frequency differs from the ConMon, a window is shorter than its frequency, or a query is missing. Its test rejects sixteen broken copies.
- kube-bench's JSON keys were checked against its source code, and the Resource Graph policy state fields against Microsoft Learn's samples. Whether `properties.timestamp` is returned by Resource Graph is confirmed on the live tenant, and the job falls back to its run time without it.
