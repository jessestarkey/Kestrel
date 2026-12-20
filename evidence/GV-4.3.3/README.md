# GV-4.3.3: Policy Publication and Awareness

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-11-06, on the demo clock |
| Story | [GV-4.3](https://github.com/jessestarkey/Kestrel/issues/1428) |
| Issue | [#1431](https://github.com/jessestarkey/Kestrel/issues/1431) |
| Performed by | Security Team (ISSM), with the Program Office |
| Approved by | Configuration Control Board, [CCB-2027-148](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None |

## What Was Done

The policy is published in the AI/ML Governance Charter. Three curricula now teach it: secure development, model and data, and control system operation. The briefing every member receives now covers reporting AI output that breaks the policy.

Mission owners who propose use cases receive it through the intake, which judges each proposal against the policy. Isolated enclaves receive it through the local delivery path Baseline Security Awareness Training already uses.

## Artifacts

| Artifact | Kind |
|---|---|
| [The training register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/training.yaml) | Real, in this repository |
| [Security Awareness and Training Procedures](https://github.com/jessestarkey/Kestrel/wiki/Security-Awareness-and-Training-Procedures) | Real, in this repository |
| Training completion records | Notional |

## How It Was Verified

- [The principles check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_principles.py) fails when a curriculum or briefing the policy names does not carry its content. [The training check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_training.py) passes with the new topics.
