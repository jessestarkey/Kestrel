# AI-1.2.1: Privacy Requirement Derivation from Data Classification and Regulatory Scope

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-1.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (privacy officer) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PT-2 (partial), PT-3 (partial), RA-8 (partial) |

## What Was Done

The privacy officer derived KESTREL's privacy requirements for the ML system from the label set, the PIA, and the AI use case inventory. The requirements file holds three of its four parts for this activity.

- **Regimes.** Four regimes apply to data a model reads: the Privacy Act under DoDI 5400.11, Section 208 of the E-Government Act, the CUI program, and the payload vendors' data rights terms.
- **Categories.** Eight categories cover everything a model trains on or reads at inference, from raw collection and dev/test imagery to security telemetry and the coding agent's user notes. Each names its CCSD rows, the use cases that read it, the authority that permits its use, and its purpose. Five are personal.
- **Requirements.** Ten numbered requirements, PR-1 to PR-10, each tied to its regimes and categories and to the SIP outcome that verifies it. PR-8 settles purpose compatibility in writing before data collected for one purpose trains or feeds a model for another.
- **The derivation rule.** A category is personal whenever one of its rows carries the General Privacy category or it draws on a PIA collection. The free-text category is declared personal beyond its labels, with the reason recorded.

A revision is event-driven. A new data source, a new use case, a changed model purpose, a new or relabeled CCSD row, or a PIA reassessment opens one.

## Artifacts

| Artifact | Kind |
|---|---|
| [The privacy requirements](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/requirements.yaml), [their check](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/check_requirements.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/test_check_requirements.py) | Real, in this repository |
| [AISP, Section 1](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan), generated in part by [plans.py](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/plans.py) | Real, in this repository |
| Program legal counsel's finding on the authorities | Notional, held with the PIA |

## How It Was Verified

- The check derives each category's personal marking from `labels.yaml` and `pia.yaml`, and confirms every approved use case reads a category that holds the data its tier answers name.
- It confirms each authority is one the PIA's legal finding covers, and each requirement cites regimes, categories, and a verifying outcome that exist.
- Its test rejects nineteen broken copies, among them a privacy row declared not personal, a use case reading nothing, and a regime no requirement cites.
