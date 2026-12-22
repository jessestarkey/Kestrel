# GV-4.6.1: Vendor AI/ML Risk Tiering and Organizational Risk Acceptance Workflow

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [GV-4.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (chief engineer), with the AI/ML Governance Review Board |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-7 (partial) |

## What Was Done

Each AI supplier now starts at the tier the supplier register gave it, rather than being rated again. The review board raises it one step, never above High, for each AI exposure a standard questionnaire misses. Microsoft, for the Azure OpenAI models, and the payload vendors are High, and the detection backbone and the coding agent's framework are Moderate.

The charter's Section 6 had Microsoft starting at Moderate, although the supplier register holds Microsoft at Tier 1. The table is now generated from the register, which corrects it. The board decides treatment but accepts nothing, so the one residual it chose to carry was routed to the Risk Acceptance Process as a request.

## Artifacts

| Artifact | Kind |
|---|---|
| [The AI supplier register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/vendor-risk.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_vendor_risk.py) and [test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check_vendor_risk.py) | Real, in this repository |
| [The board decision record](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/board.yaml) | Real, in this repository |
| [The AI/ML Governance Charter](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Governance-Charter), Section 6 | Real, in this repository |
| [The acceptance request](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/acceptances.yaml) | Real, in this repository |

## How It Was Verified

- The check fails when a starting tier departs from the supplier register, or an AI tier departs from the rule.
- It fails when an outside model or dataset in the catalog has no tier, or no board decision approved a tier.
