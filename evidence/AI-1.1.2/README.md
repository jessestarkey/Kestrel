# AI-1.1.2: Self-Reported AI Risk and Data Profile Questionnaire

> **Notional system.** KESTREL is fictional, and so are the people named here. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-16, on the demo clock |
| Story | [AI-1.1](https://github.com/jessestarkey/Kestrel/issues/691) |
| Issue | [#693](https://github.com/jessestarkey/Kestrel/issues/693) |
| Performed by | Ingrid Solberg, ML Team lead |
| Approved by | Jordan Ellery, PMO ISSE |
| Controls supported | None of its own, since the answers are self-reported rather than a categorization or an assessment |

## What Was Done

The AI section asks five fixed questions. They cover the data the use case reads, the model's origin, who can reach it, its effect, and whether its output can affect a flight, an aircraft, or a partner release. The fifth question is new, since the charter's tier criteria need it. Each answer maps onto those criteria, so a request proposes a tier with the same rule the inventory check uses.

The answers are recorded as self-reported and unverified, and the board adjudicates the tier. For the seven current use cases, every proposed tier matches the tier in the inventory.

## Artifacts

| Artifact | Kind |
|---|---|
| [The application intake request type](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/intake.yaml), with its AI section, and [its logic](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/intake.py) | Real, in this repository. The Jira request type is Notional. |
| [AI/ML Security Plan Section 1](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#1-use-case-intake-and-privacy-requirements), version 0.3 | Real, in this repository |
| [The shared tier rule](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/tiers.py) | Real, in this repository |
| [The seven AI intake records](https://github.com/jessestarkey/Kestrel/tree/main/infra/jira/records), one per use case | Real, in this repository. The service desk requests are Notional. |
| [The intake check](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/check.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/test_check.py) | Real, in this repository |

## How It Was Verified

- The intake check passes on all ten filed records, and runs in the Validate infrastructure workflow on every change. Its test routes sample requests, proposes three AI tiers, judges six AI sections, and rejects sixteen broken settings.
- The check fails if the questions differ from AISP Section 1, if the answers leave any tier criterion unset, or if a request proposes a tier its answers do not give.
