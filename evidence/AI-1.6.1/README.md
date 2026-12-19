# AI-1.6.1: Robustness Requirement Derivation from Threat Model and Use Case Criticality

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-29, on the demo clock |
| Story | [AI-1.6](https://github.com/jessestarkey/Kestrel/issues/712) |
| Issue | [#713](https://github.com/jessestarkey/Kestrel/issues/713) |
| Performed by | Jordan Ellery, PMO ISSE, with the ML Team lead |
| Approved by | Configuration Control Board, [CCB-2027-139](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-9 (partial) |

## What Was Done

The robustness register applies AISP Section 3 to each of the seven use cases. It records each use case's mission criticality, judged against everything it can reach, and the properties its threat model requires. For example, onboard detection must hold under weather, sensor faults, camouflage, and RF deception.

The check derives each use case's oversight mode from its inventory answers and its assurance level from the AISP's matrix. A level that differs from the AISP's table, or that disagrees with the charter's tier, fails it. Each model is held to the highest level among the use cases it serves, so the foundation model is tested at AL 4.

## Artifacts

| Artifact | Kind |
|---|---|
| [The robustness register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/robustness.yaml) | Real, in this repository |
| [AISP Section 3](https://github.com/jessestarkey/Kestrel/blob/main/tools/github/wiki/AI-ML-Security-Plan.md) | Real, in this repository |

## How It Was Verified

- [The robustness check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_robustness.py) passes all seven use cases. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check_robustness.py) rejects 18 broken copies, such as a level the matrix does not give, oversight that would lower a level, and a level outside the tier.
