# AI-8.10.3: System Prompt Security Review and Injection Hardening

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [AI-8.10](https://github.com/jessestarkey/Kestrel/issues/907) |
| Issue | [#910](https://github.com/jessestarkey/Kestrel/issues/910) |
| Performed by | Priya Raman, Tomás Herrera, and Kendra Voss, ISSOs |
| Approved by | [CCB-2027-165](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-4 (partial) |

## What Was Done

The system prompt inventory now names the hardening elements a prompt must carry for its use case's tier, each with the pattern that shows it is present. Every prompt anchors its role, marks untrusted input as data, refuses instructions inside that input, and withholds its own text. A Moderate or High use case's prompt also limits what the agent may do. The inventory also names the patterns a prompt may never hold: embedded secrets, raw input slots, override paths, and grants of capability.

Each version records an ISSO's review against those elements. The reviewer may be neither the author nor the requester, and the review must pass with no open finding. The four existing prompts predate this review, so each carries a backfilled review.

## Artifacts

| Artifact | Kind |
|---|---|
| [The system prompt inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/prompts/register.yaml) | Real, in this repository |
| [AISP Section 2, prompt review and audit](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#2-model-selection-component-vetting-and-third-party-api-governance) | Real, in this repository |

## How It Was Verified

- [The prompt check](https://github.com/jessestarkey/Kestrel/blob/main/infra/prompts/check.py) fails a prompt that lacks a hardening element its tier needs or holds a blocked pattern, a review by the author or requester, or an open finding. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/prompts/test_check.py) refuses 27 broken copies.
