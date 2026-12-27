# AI-1.2.3: Privacy Requirement Sign-Off and Baseline

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-29, on the demo clock |
| Story | [AI-1.2](https://github.com/jessestarkey/Kestrel/issues/696) |
| Issue | [#699](https://github.com/jessestarkey/Kestrel/issues/699) |
| Performed by | Program Office (privacy officer) |
| Approved by | Configuration Control Board, [CCB-2027-141](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PT-2 (partial) |

## What Was Done

The privacy requirement set is baselined as version 1.0. Four signatories reviewed it: Mei Hartigan as privacy officer, Samuel Okafor as program legal counsel, Ingrid Solberg as ML Team lead, and Marcus Oyelaran as ISSM. The privacy officer is a required signatory, since confirming the PT-2 authority determination is that role's. The Configuration Control Board approved it under [CCB-2027-141](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log).

The baseline records a SHA-256 digest of the regimes, categories, and requirements. A changed requirement therefore fails the check until a new version is approved and its digest recorded, and the superseded version stays in the history. Training set approvals, the training data privacy controls, privacy-attack testing, and inference-time PII handling each cite the baseline version they were measured against.

## Artifacts

| Artifact | Kind |
|---|---|
| [The privacy requirements](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/requirements.yaml), [their check](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/check_requirements.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/test_check_requirements.py) | Real, in this repository |
| [AISP, Section 1](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan), generated in part by [plans.py](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/plans.py), The baseline | Real, in this repository |
| The signatories' signed review record | Notional, held in Confluence |

## How It Was Verified

- The check recomputes the digest and fails when it differs from the recorded one. Its test changes PR-4's recall floor without a new baseline and confirms the check rejects it.
- The check confirms the board's privacy officer, read from `tools/ai/board.yaml`, is a required signatory, and that the approval cites a board decision.
