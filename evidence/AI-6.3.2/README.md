# AI-6.3.2: Red-Team Sign-Off and Residual-Risk Acceptance

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-6.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (PMO ISSE) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

Each certification record now carries a red team sign-off by a certifying reviewer, deciding the findings still open at the gate one at a time. A High or Critical finding is either closed on verification or carried under a granted acceptance in the risk acceptance register that is in force on the sign-off date.

The acceptance must name that finding, and the team the finding blocks never grants it. The PMO ISSE may accept a Very Low finding, and anything above goes to the government AO under Risk Acceptance Process, since every certification touches CCSD row 8 or 10. Each acceptance carries its compensating controls and an expiration, and it is decided again at the next certification. A finding accepted with remediation intent still opens a POA&M item.

The certification-record job withholds promotion while any open must-fix finding lacks such a decision.

No exercise has reported, so no finding has been signed off and no acceptance has been requested.

## Artifacts

| Artifact | Kind |
|---|---|
| [The certification register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/certification.yaml), sign-off rules | Real, in this repository |
| [The certification gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/certification_gate.py), red team step | Real, in this repository |
| [The risk acceptance register](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/acceptances.yaml), where each acceptance is logged | Real, in this repository |
| [AISP Section 7](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#7-deployment-risk-and-optimization-governance), red team findings at the gate | Real, in this repository |
| Each candidate's signed decision and its eMASS acceptance | Notional, after RT-2029-01 reports |

## How It Was Verified

- The test passes a notional record dated in 2099 whose High finding the government AO accepted.
- It fails a High finding neither closed nor accepted, an expired acceptance, and an acceptance for another finding.
- It fails an acceptance granted by the blocked team, a Low acceptance by the PMO ISSE, and a sign-off by the owning team.
