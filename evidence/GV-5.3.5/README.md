# GV-5.3.5: SSP Narrative Consistency Check

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [GV-5.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with each narrative's author deciding each flag |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PL-2 |

## What Was Done

`consistency.py` splits each capability narrative into numbered sentences. It pairs them with the outcome's SADD intents, the Security Implementation Plan's selections, and the Real artifact files the outcome's evidence names, such as configuration held as code. The compliance review assistant marks each sentence a source supports or contradicts, with a quoted passage. A script flags every sentence with no verified support and every contradicted one, and files the flags pending in the SSP's `consistency.yaml`. The narrative's author, the ISSM or an ISSO, decides each flag within 30 days, and the check fails an accepted flag whose sentence is still in the narrative. SSP Section 9 sets when it runs. The SSP's version and history lines are unchanged.

It runs as a task of the alert triage assistant (AIUC-006), so it calls the foundation model through the AI gateway as the alert-triage principal, under the KESTREL AI Alert Triage Arc managed identity. No new identity, use case, or gateway principal was added. The record text goes to the model between untrusted-data markers, under the compliance review prompt, PRM-007. Each answer line must cite a record that was in its request and quote a passage that appears in that record, and a line that fails either test is dropped before anyone reads it. The task enters use with the assistant service, so the review record holds no runs yet.

## Artifacts

| Artifact | Kind |
|---|---|
| [The consistency script](https://github.com/jessestarkey/Kestrel/blob/main/tools/ssp/consistency.py), [its record](https://github.com/jessestarkey/Kestrel/blob/main/tools/ssp/consistency.yaml), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ssp/test_consistency.py) | Real, in this repository |
| [The shared review module](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/review_assist.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_review_assist.py) | Real, in this repository |
| [The compliance review prompt](https://github.com/jessestarkey/Kestrel/blob/main/infra/prompts/compliance-review.md), PRM-007 in [the prompt register](https://github.com/jessestarkey/Kestrel/blob/main/infra/prompts/register.yaml) | Real, in this repository |
| [The task's entry under AIUC-006](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/use-cases.yaml) and [the charter's task table](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Governance-Charter#7-ai-assistance-in-security-functions) | Real, in this repository |
| [SSP Section 9](https://github.com/jessestarkey/Kestrel/blob/main/tools/ssp/index.src.md) | Real, in this repository |
| The first run's flags and decisions | Notional |

## How It Was Verified

- `consistency.py --plan AP-2 RK-1` builds 327 requests, each under the gateway's limit.
- `consistency.py --check` holds each decision to the ISSM or an ISSO, and its test confirms an unsupported sentence becomes a flag and an accepted flag left in the narrative fails.
- `review_assist.py`'s test confirms a line citing a record outside its request, or quoting text the record lacks, is dropped, and that a request stays under the gateway's prompt limit.
- `check_assistants.py` rule (6) holds the task to a SIP activity, a decision owner, CCSD rows inside the assistant's boundary, a cadence, a decision window, a review record, and a fallback. Its test rejects a task that may approve, one reading a row outside the boundary, one with no owner, one under a non-SIP activity, one with no review record, and one with no decision window.
- The output guard's citation rule for the alert-triage principal matches the `[rec:ID]` citations, so an answer with none is withheld.
