# GV-4.4.4: AI/ML Governance Posture Report

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-08-05, on the demo clock |
| Story | [GV-4.4](https://github.com/jessestarkey/Kestrel/issues/1432) |
| Issue | [#1436](https://github.com/jessestarkey/Kestrel/issues/1436) |
| Performed by | Program Office (PMO ISSE), for the chief engineer |
| Approved by | Configuration Control Board, [CCB-2027-128](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PM-6 (partial) |

## What Was Done

The AI/ML Governance Charter's Section 8 is now generated from the registers that own each figure, so it is a governance record rather than a hand-kept snapshot. [The posture report script](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/posture.py) recomputes nothing. It reads the use case inventory, the board's decision record, the charter's supplier tiers and regulatory gaps, and the Assets model records.

The measures table shows use cases by tier, approvals, the decision backlog, open board conditions with the earliest due date, open threat model conditions, escalations, AI suppliers by tier, and open regulatory gaps. The model inventory lists each KESTREL model with its Assets record, approved environments, accountable owner, mission criticality, classification, and use cases. Each vendor-hosted model is listed with the use cases on it until Vendor Model Registration records it.

Each quarter the PMO ISSE exports the section with the demo clock's date as a dated record, converts it to PDF, and sends it to the steering committee and the government AO. They read it without access to any register, and the export also feeds the leadership posture dashboard.

The old Section 8 carried hand-written tables dated 2026-11-25. They listed the embedding model as KESTREL-built and gave criticality as tiers, both of which the Assets records now contradict, so the generated tables replace them.

## Artifacts

| Artifact | Kind |
|---|---|
| [The posture report script](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/posture.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_posture.py) | Real, in this repository |
| [The charter build](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/build.py) and [the charter's Section 8](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Governance-Charter#8-aiml-governance-posture-report) | Real, in this repository |
| The quarterly exports, their PDFs, and the steering committee packs | Notional, would exist in a live system |

## How It Was Verified

- The charter build writes the posture tables, and its check fails when Section 8 differs from the registers. It runs in the validation workflow with the board's check.
- The posture test changes one register at a time and confirms the matching figure moves. It covers a retired use case, a new proposal, a closed condition, an escalation, and closed threat model conditions, 12 cases in all.
- The test also writes an export to a temporary file and confirms it carries both tables and its date.
