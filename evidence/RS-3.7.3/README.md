# RS-3.7.3: Cross-Incident Pattern Analysis

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RS-3.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the lessons-learned review deciding each pattern |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-4 (partial) |

## What Was Done

`patterns.py` gathers the closed incident records from the Jira Service Management export, each held exercise with its packet and evidence, and the improvement register. The compliance review assistant names each cause, gap, or delay that recurs, and a pattern is kept only when it quotes at least two different incidents or exercises. Each verified pattern is filed pending in `patterns.yaml` for the next lessons-learned review, which the incident lead runs and which decides it within 60 days. An accepted pattern becomes an improvement item that names it, through a new optional `pattern` field. No severity 1 or 2 incident has occurred, so today the records are the held exercises. IRP Section 7 sets the procedure.

It runs as a task of the alert triage assistant (AIUC-006), so it calls the foundation model through the AI gateway as the alert-triage principal, under the KESTREL AI Alert Triage Arc managed identity. No new identity, use case, or gateway principal was added. The record text goes to the model between untrusted-data markers, under the compliance review prompt, PRM-005. Each answer line must cite a record that was in its request and quote a passage that appears in that record, and a line that fails either test is dropped before anyone reads it. The task enters use with the assistant service, so the review record holds no runs yet.

## Artifacts

| Artifact | Kind |
|---|---|
| [The pattern script](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/patterns.py), [its record](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/patterns.yaml), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/test_patterns.py) | Real, in this repository |
| [The improvement register's pattern field](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/improvements.yaml) | Real, in this repository |
| [The shared review module](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/review_assist.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_review_assist.py) | Real, in this repository |
| [The compliance review prompt](https://github.com/jessestarkey/Kestrel/blob/main/infra/prompts/compliance-review.md), PRM-005 in [the prompt register](https://github.com/jessestarkey/Kestrel/blob/main/infra/prompts/register.yaml) | Real, in this repository |
| [The task's entry under AIUC-006](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/use-cases.yaml) and [the charter's task table](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Governance-Charter#7-ai-assistance-in-security-functions) | Real, in this repository |
| [IRP Section 7](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#7-response-performance-metrics-and-continuous-improvement) | Real, in this repository |
| The first semi-annual run's patterns and decisions | Notional |

## How It Was Verified

- `patterns.py --plan` builds one request from the five exercise and improvement records.
- `patterns.py --check` drops a pattern quoting fewer than two incidents or exercises, and fails an improvement item naming a pattern nobody accepted. Its test covers both.
- `review_assist.py`'s test confirms a line citing a record outside its request, or quoting text the record lacks, is dropped, and that a request stays under the gateway's prompt limit.
- `check_assistants.py` rule (6) holds the task to a SIP activity, a decision owner, CCSD rows inside the assistant's boundary, a cadence, a decision window, a review record, and a fallback. Its test rejects a task that may approve, one reading a row outside the boundary, one with no owner, one under a non-SIP activity, one with no review record, and one with no decision window.
- The output guard's citation rule for the alert-triage principal matches the `[rec:ID]` citations, so an answer with none is withheld.
