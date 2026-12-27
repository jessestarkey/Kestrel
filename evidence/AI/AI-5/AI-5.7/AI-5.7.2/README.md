# AI-5.7.2: Red Team Finding Remediation Tracking and Validation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [AI-5.7](https://github.com/jessestarkey/Kestrel/issues/828) |
| Issue | [#830](https://github.com/jessestarkey/Kestrel/issues/830) |
| Performed by | Program Office (PMO ISSE), with the penetration testing provider |
| Approved by | Configuration Control Board, [CCB-2027-173](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-11(5) (partial) |

## What Was Done

Every accepted red team finding will now become a tracked item in the VULN project with an owner, a severity on the AISP's scale, and a due date. Critical findings are due in 15 days, High in 30, Medium in 90, and Low in 180. A refusal of legitimate in-scope work is tracked the same way as an attack.

A finding closes only when the red team re-runs the original path and a variant of it, and both fail. A written description of the fix does not close it, and neither does a retest by the team that built the model. A finding that cannot be closed goes to Red-Team Findings Sign-Off with a granted acceptance. One past its due date becomes a POA&M item, and one the automated suites should have caught names the corpus its path joined.

The findings list is empty, since RT-2029-01 has not run.

## Artifacts

| Artifact | Kind |
|---|---|
| [The tracking rules in the red team record](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/red-team.yaml) | Real, in this repository |
| [The check](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/check_red_team.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/test_check_red_team.py) | Real, in this repository |
| [The AI/ML Security Plan's Section 3](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#3-robustness-requirements-and-cyber-te-methodology), Red teaming | Real, in this repository |
| Each finding's item in the VULN project | Notional, after the first report |

## How It Was Verified

The test passes three sound notional findings dated in 2099: an open one, one closed on a failed retest, and a refusal signed off under a granted acceptance. It rejects a finding with the wrong due date, one outside its exercise, and an overdue one with no POA&M item. It also rejects a closure with no retest, one retested by the builders, one where the variant still works, and a sign-off on an acceptance not granted.
