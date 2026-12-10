# AI-1.1.3: Governance Risk-Tier Routing and Review Board Submission

> **Notional system.** KESTREL is fictional, and so are the people named here. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-16, on the demo clock |
| Story | [AI-1.1](https://github.com/jessestarkey/Kestrel/issues/691) |
| Issue | [#694](https://github.com/jessestarkey/Kestrel/issues/694) |
| Performed by | Jordan Ellery, PMO ISSE |
| Approved by | Jordan Ellery, PMO ISSE |
| Controls supported | SA-3 (partial) |

## What Was Done

Intake approval of an AI request opens the AI review item, which holds the use case until the board's decision is recorded against it. It also opens a draft threat model for every tier, seeded from the intake answers, so the board sees threats before it decides. This is a recorded deviation from the design, which opens threat modeling only after approval. No data engineering or training starts while the review is open, and from Phase 2 the training pipeline refuses a use case without an approval.

The seven use cases were submitted to the board on 2027-12-16. The board must decide a Low use case within 5 business days and any other within 10.

## Artifacts

| Artifact | Kind |
|---|---|
| [The application intake request type](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/intake.yaml), with its AI section, and [its logic](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/intake.py) | Real, in this repository. The Jira request type is Notional. |
| [AI/ML Security Plan Section 1](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#1-use-case-intake-and-privacy-requirements), version 0.3 | Real, in this repository |
| [The seven AI intake records](https://github.com/jessestarkey/Kestrel/tree/main/infra/jira/records), one per use case | Real, in this repository. The service desk requests are Notional. |
| [The intake check](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/check.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/test_check.py) | Real, in this repository |
| [The board check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_board.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check_board.py) | Real, in this repository |
| [Decision CCB-2027-060](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |

## How It Was Verified

- The intake check passes on all ten filed records, and runs in the Validate infrastructure workflow on every change. Its test routes sample requests, proposes three AI tiers, judges six AI sections, and rejects sixteen broken settings.
- The check fails if an AI request does not open both its review and its threat model, or if the review is decided by anyone but the board. The board check fails when a submitted use case waits undecided past its tier's turnaround.
