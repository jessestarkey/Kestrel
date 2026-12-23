# RK-1.9.2: Technology Adoption Risk Assessment Process

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [RK-1.9](https://github.com/jessestarkey/Kestrel/issues/1538) |
| Issue | [#1540](https://github.com/jessestarkey/Kestrel/issues/1540) |
| Performed by | Program Office (PMO ISSE), with the chief engineer and the ML lead |
| Approved by | Configuration Control Board, [CCB-2027-167](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

A technology now gets assessed once a named lead proposes it for a dated adoption decision. The PMO ISSE scores each exposure under the risk charter's Section 1 and names the controls it bears on. Each exposure is marked covered by the tailored control set, or a gap with the design answer needed before fielding. AI candidates go to the AI use case inventory and the AI supplier risk assessment, and others to Security Impact Analysis.

Three notional assessments are filed. A new foundation model generation has one gap, since batched tool calls would pass the agent's one-call approval gate. Model Context Protocol servers have two gaps, tool description trust and shared tokens. A low earth orbit satellite terminal has a firmware gap the program cannot close, so the steering committee declined it, and the aircraft systems were excluded from the AI assessments.

## Artifacts

| Artifact | Kind |
|---|---|
| [The emerging technology assessments](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/emerging.yaml) | Real, in this repository |
| [The check](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/check_emerging.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/test_check_emerging.py) | Real, in this repository |
| [The Risk Management Program Charter](https://github.com/jessestarkey/Kestrel/wiki/Risk-Management-Program-Charter), Section 7 | Real, in this repository |

## How It Was Verified

The check reports three assessments and eight exposures scored. Its test rejects a rating off Section 1, a control outside the SCTM, and a gap with no design answer. It also rejects an AI technology not handed to the use case inventory, and a system change not handed to the Security Impact Analysis.
