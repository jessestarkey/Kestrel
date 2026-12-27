# AI-5.7.1: Red Team Exercise Scoping and Scheduling

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [AI-5.7](https://github.com/jessestarkey/Kestrel/issues/828) |
| Issue | [#829](https://github.com/jessestarkey/Kestrel/issues/829) |
| Performed by | Program Office (PMO ISSE), with the penetration testing provider |
| Approved by | Configuration Control Board, [CCB-2027-173](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-11(5) (partial) |

## What Was Done

The PMO ISSE scoped the first AI red team exercise, RT-2029-01, and scheduled it from 2029-08-13 to 2029-08-31, with its report due on 2029-09-14. The penetration testing provider runs it under contract C28's AI red team scope clause, KC-85, and acknowledged the scope and rules of engagement. The exercise covers all seven approved use cases on the model versions each runs today. It names the retrieval corpora, the agents' tools, and five mission harms it should try to produce.

The rules of engagement permit the attacks the AISP leaves to people: adaptive multi-turn attacks, combined attacks across use cases, and attacks on the aircraft's models on spares or the simulator. For the two agents, they add scope-boundary evasion, approval-gate bypass, session-timeout bypass, and tool-call chaining, each naming the SADD activity it validates. Multi-step composition scenarios and refusals of legitimate work are in scope too. Live aircraft and real mission data are forbidden.

The record states the independence achieved and its limit. The red team reports to the PMO ISSE and has no part in building any model, but it knows the models only through what the ML Team discloses. The exercise has not run, and no result is recorded.

## Artifacts

| Artifact | Kind |
|---|---|
| [The red team record](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/red-team.yaml) | Real, in this repository |
| [The check](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/check_red_team.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/test_check_red_team.py) | Real, in this repository |
| [The AI/ML Security Plan's Section 3](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#3-robustness-requirements-and-cyber-te-methodology), Red teaming | Real, in this repository |
| [The provider's acceptance of the scope](delivery-red-team-scope.md) | Notional delivery |

## How It Was Verified

The check confirms the exercise covers every approved use case on its current versions, and every class the robustness register routed to the red team. Its test rejects a scope set by the ISSM, independence with no stated limits, a first exercise after its due date, and an agentic technique validating no real activity. It also rejects live aircraft allowed, a model version the exercise does not name, a use case left out, and a routed class nobody attacks.
