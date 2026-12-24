# AI-9.9.1: Scheduled Adversarial Suite Re-Execution Against Fielded Models

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-9.9](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (PMO ISSE), with the ML Team and mission teams |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CA-7 (partial) |

## What Was Done

The [re-testing register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/retesting.yaml) sets each fielded target's schedule by class and assurance level. Jailbreak and injection run monthly at AL 4, which makes the mission-planning agent monthly, and every other class and level runs each quarter. Poisoning and privacy attacks wait for each retraining.

The [re-test tool](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/retest.py) computes every due date from the target's certification, and decides each result against the thresholds the target was certified on. The suites run against a production-equivalent instance under the test identity, and onboard models run on a spare aircraft or the simulator. Each result is appended as a dated addendum to the target's AI Cyber T&E Plan and Report. The [operational re-test template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/operational-retest.gitlab-ci.yml) plans each month and decides each run.

No target is certified yet, so no re-test is due and none is recorded.

## Artifacts

| Artifact | Kind |
|---|---|
| [The re-testing register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/retesting.yaml) | Real, in this repository |
| [The re-test tool](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/retest.py) | Real, in this repository |
| [The re-testing check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_retesting.py) | Real, in this repository |
| [The operational re-test template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/operational-retest.gitlab-ci.yml) | Real, in this repository |
| [AISP Section 3](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#3-robustness-requirements-and-cyber-te-methodology), operational re-testing | Real, in this repository |
| Each re-test result and addendum | Notional, from the first certified target |

## How It Was Verified

- The tool test schedules a notional agent monthly from a month after its certification, and cloud detection quarterly on month ends.
- It schedules nothing for an uncertified target, and decides an AL 4 injection result below its minimum as a breach.
- The check rejects a quarterly agent, a half-yearly class, a missing use case, and an edge model tested on the fleet.
