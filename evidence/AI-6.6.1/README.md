# AI-6.6.1: Rollback/Kill-Switch Mechanism Validation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-6.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | ML Team, with Fleet Operations |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CP-10(4) (partial), CP-12 (partial) |

## What Was Done

Before certification, an operator now rehearses each candidate's rollback and kill switch with the tools AI-8.14 built, as in an incident. The rollback runs through `tools/ai/rollback.py` and the switches through `tools/ai/kill_switch.py`, so the rehearsal tests the real path rather than a copy. No new mechanism was built.

The steps depend on the candidate. A cloud model rolls back to its prior certified version and trips its API switch, both automatically and by hand. A language model use case trips its principal switch, since its vendor-hosted model has no rollback. An agent is also suspended at its containment level after its session snapshot. An edge model reverts on a spare aircraft and turns onboard detection off. Every rehearsal ends by reinstating out of safe mode.

The certification gate holds each rehearsal to the tools. It calls rollback.py's plan for the cutover and requires the reverted configuration to be the prior certified set it names, with feature transformation, prompt template, and input schema as well as the weights. Every switch flipped must be one kill_switch.py can flip. A model's first certified version has nothing to roll back to, so rollback.py's own refusal shows its safe mode is its only stop.

The ML stage cluster is not built, so ML Dev/Test stands in for it and each record notes the substitution. The AI gateway exists only in ML Prod. The switch steps flip the candidate's own API or principal switch there, in a window the owning team announces.

No candidate has entered the gate, so no rehearsal is recorded.

Items to confirm on a live system:
- How long an API Management named value change takes to reach the gateway's policy, since it bounds the safe-mode time a rehearsal can measure.
- That ML Dev/Test serves each first-party model as the same blue-green pair as ML Prod, so a cutover there is representative.

## Artifacts

| Artifact | Kind |
|---|---|
| [The certification register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/certification.yaml), rollback readiness rules | Real, in this repository |
| [The certification gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/certification_gate.py), rehearsal step | Real, in this repository |
| [The rollback tool](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/rollback.py) and [the switch tool](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/kill_switch.py), unchanged | Real, in this repository |
| [AISP Section 7](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#7-deployment-risk-and-optimization-governance), rollback readiness | Real, in this repository |
| Each candidate's timed rehearsal | Notional, after the first candidate |

## How It Was Verified

- The test passes a notional first-version rehearsal and a second-version cutover, both dated in 2099, through the real rollback.py.
- It fails a first version claimed when a prior version exists, a second version with no cutover, and a warm side holding another version. It also fails a target withdrawn from the registry, weights reverted alone, and another serving configuration restored.
- It fails an agent rehearsed without its snapshot, a rehearsal that never reinstated, an unlisted environment, an unrecorded substitution, a switch the tool cannot flip, and a missing time.
