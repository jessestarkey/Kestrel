# AI-6.4.1: Risk Acceptance Decision Capture and Approval Routing

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-6.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (PMO ISSE) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-7 (partial) |

## What Was Done

KESTREL keeps one [risk acceptance register](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/acceptances.yaml), which stands in for eMASS, so AI gate acceptances extend it rather than starting a parallel log. An acceptance a gate needs now carries an ai_gate block. It names the gate, the model version or configuration, the use cases, the certification record, and the gate finding by reference.

The [route function](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/acceptances.py) gives the authority for each acceptance. The ladder decides first from the rating and the flight safety rows, and every gate acceptance touches CCSD row 8 or 10. The PMO ISSE therefore decides only Very Low, the AO decides Low and Moderate, and nothing higher is carried. At AL 4 every acceptance is the AO's, as AISP Section 3 requires. The [acceptance check](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/check_acceptances.py) now fails an AI gate acceptance that breaks any of these rules.

No AI gate acceptance exists yet, since no candidate has entered a gate. The release score, optimization, and re-test gates read acceptances from this register.

## Artifacts

| Artifact | Kind |
|---|---|
| [The risk acceptance register](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/acceptances.yaml) | Real, in this repository |
| [The routing function](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/acceptances.py) | Real, in this repository |
| [The acceptance check, rule 9](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/check_acceptances.py) | Real, in this repository |
| [AISP Section 7](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#7-deployment-risk-and-optimization-governance), the risk acceptance and approval log | Real, in this repository |
| Each gate acceptance's eMASS record | Notional, once a gate needs one |

## How It Was Verified

- The test passes a sound notional AO acceptance on the mission-planning agent and a Very Low AL 3 acceptance granted by the PMO ISSE.
- It rejects an unknown gate, a missing certification record, a restated finding, an acceptance outside rows 8 and 10, a PMO ISSE grant at AL 4, and an unknown use case.
