# AI-1.1.4: Routing and Handoff to Scoping, Requirements, and Design

> **Notional system.** KESTREL is fictional, and so are the people named here. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-16, on the demo clock |
| Story | [AI-1.1](https://github.com/jessestarkey/Kestrel/issues/691) |
| Issue | [#695](https://github.com/jessestarkey/Kestrel/issues/695) |
| Performed by | Jordan Ellery, PMO ISSE |
| Approved by | Jordan Ellery, PMO ISSE |
| Controls supported | None of its own, since it is the mechanical consequence of the board decision |

## What Was Done

On a recorded approval, Automation for Jira opens the use case's privacy requirements item. It assigns that item and the threat model to the model owner, and carries forward the AI section, the answers, and the board's tier. Every approval also carries a standing condition: the finished threat model, due before any corpus is assembled.

## Artifacts

| Artifact | Kind |
|---|---|
| [The application intake request type](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/intake.yaml), with its AI section, and [its logic](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/intake.py) | Real, in this repository. The Jira request type is Notional. |
| [AI/ML Security Plan Section 1](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#1-use-case-intake-and-privacy-requirements), version 0.3 | Real, in this repository |
| [The intake check](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/check.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/test_check.py) | Real, in this repository |
| [The board check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_board.py) | Real, in this repository |

## How It Was Verified

- The intake check passes on all ten filed records, and runs in the Validate infrastructure workflow on every change. Its test routes sample requests, proposes three AI tiers, judges six AI sections, and rejects sixteen broken settings.
- The check fails if an approval does not open the privacy requirements. The board check fails if an approval lacks the threat model condition, or if a use case is certified before that condition closed.
