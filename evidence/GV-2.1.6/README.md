# GV-2.1.6: Policy-to-Control Gap Analysis

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [GV-2.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with each document owner and the ISSM deciding each gap |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PM-1 (partial) |

## What Was Done

`gap.py` pairs each section of the policy and each standard in the policy map with the statement text of each control the document carries, from the NIST SP 800-53 Rev 5 catalog. The statement text is trimmed from NIST's OSCAL catalog into `control-statements.json`, for every control in the SCTM. For the policy it uses each family's first control, part a.1. The compliance review assistant names each control part a section addresses, with a quoted passage. A script, not the model, lists every part no verified passage addresses as a gap, so the model is never asked to assert a gap. The document's owner and the ISSM decide each gap within 60 days, and an accepted gap names the page revision that closes it. Governance Program Charter Section 1 sets the procedure.

It runs as a task of the alert triage assistant (AIUC-006), so it calls the foundation model through the AI gateway as the alert-triage principal, under the KESTREL AI Alert Triage Arc managed identity. No new identity, use case, or gateway principal was added. The record text goes to the model between untrusted-data markers, under the compliance review prompt, PRM-005. Each answer line must cite a record that was in its request and quote a passage that appears in that record, and a line that fails either test is dropped before anyone reads it. The task enters use with the assistant service, so the review record holds no runs yet.

## Artifacts

| Artifact | Kind |
|---|---|
| [The gap analysis script](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/gap.py), [its record](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/gap-analysis.yaml), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/test_gap.py) | Real, in this repository |
| [The control statement text](https://github.com/jessestarkey/Kestrel/blob/main/tools/sctm/data/control-statements.json), from NIST's OSCAL SP 800-53 Rev 5.2.0 catalog | Real, in this repository |
| [The shared review module](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/review_assist.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_review_assist.py) | Real, in this repository |
| [The compliance review prompt](https://github.com/jessestarkey/Kestrel/blob/main/infra/prompts/compliance-review.md), PRM-005 in [the prompt register](https://github.com/jessestarkey/Kestrel/blob/main/infra/prompts/register.yaml) | Real, in this repository |
| [The task's entry under AIUC-006](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/use-cases.yaml) and [the charter's task table](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Governance-Charter#7-ai-assistance-in-security-functions) | Real, in this repository |
| [Governance Program Charter Section 1](https://github.com/jessestarkey/Kestrel/wiki/Governance-Program-Charter#1-purpose-scope-and-policy-framework) | Real, in this repository |
| The first yearly run's gaps and decisions | Notional |

## How It Was Verified

- `gap.py --plan` builds 245 requests across 14 documents, each under the gateway's limit.
- `gap.py --check` adds a rule that every SCTM control has statement text, and its test confirms a part with no verified passage becomes a gap and an accepted gap naming no page fails.
- `review_assist.py`'s test confirms a line citing a record outside its request, or quoting text the record lacks, is dropped, and that a request stays under the gateway's prompt limit.
- `check_assistants.py` rule (6) holds the task to a SIP activity, a decision owner, CCSD rows inside the assistant's boundary, a cadence, a decision window, a review record, and a fallback. Its test rejects a task that may approve, one reading a row outside the boundary, one with no owner, one under a non-SIP activity, one with no review record, and one with no decision window.
- The output guard's citation rule for the alert-triage principal matches the `[rec:ID]` citations, so an answer with none is withheld.
