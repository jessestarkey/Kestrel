# RK-1.8.4: POA&M Consistency Review

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RK-1.8](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the owning teams deciding each flag through the ISSM |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CA-5 (partial) |

## What Was Done

`consistency.py` gathers each open POA&M item with the related items that share its controls, the files the item names, the risk register entries that cite it, and the last monthly review. The compliance review assistant flags each place two records disagree, quoting both, and each verified flag is filed pending in `consistency.yaml`. The ISSM routes each flag to the item's owning team, which decides it within 30 days. An accepted flag changes the item only through a rebaseline or a correction naming it, under a new `corrections` list and `flag` key in `poam.yaml`. The Plan of Action and Milestones page, Section 2, sets the procedure.

It runs as a task of the alert triage assistant (AIUC-006), so it calls the foundation model through the AI gateway as the alert-triage principal, under the KESTREL AI Alert Triage Arc managed identity. No new identity, use case, or gateway principal was added. The record text goes to the model between untrusted-data markers, under the compliance review prompt, PRM-005. Each answer line must cite a record that was in its request and quote a passage that appears in that record, and a line that fails either test is dropped before anyone reads it. The task enters use with the assistant service, so the review record holds no runs yet.

## Artifacts

| Artifact | Kind |
|---|---|
| [The review script](https://github.com/jessestarkey/Kestrel/blob/main/tools/poam/consistency.py), [its record](https://github.com/jessestarkey/Kestrel/blob/main/tools/poam/consistency.yaml), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/poam/test_consistency.py) | Real, in this repository |
| [The POA&M register's correction fields](https://github.com/jessestarkey/Kestrel/blob/main/tools/poam/poam.yaml) | Real, in this repository |
| [The shared review module](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/review_assist.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_review_assist.py) | Real, in this repository |
| [The compliance review prompt](https://github.com/jessestarkey/Kestrel/blob/main/infra/prompts/compliance-review.md), PRM-005 in [the prompt register](https://github.com/jessestarkey/Kestrel/blob/main/infra/prompts/register.yaml) | Real, in this repository |
| [The task's entry under AIUC-006](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/use-cases.yaml) and [the charter's task table](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Governance-Charter#7-ai-assistance-in-security-functions) | Real, in this repository |
| [Plan of Action and Milestones, Section 2](https://github.com/jessestarkey/Kestrel/wiki/Plan-of-Action-and-Milestones#2-milestone-monitoring-and-reporting) | Real, in this repository |
| The first monthly run's flags and decisions | Notional |

## How It Was Verified

- `consistency.py --plan` builds one request from the two open items and their five related records.
- `consistency.py --check` adds a rule that a rebaseline or correction citing a flag must cite an accepted one, and its test rejects a correction citing a rejected flag and an accepted flag never applied.
- `review_assist.py`'s test confirms a line citing a record outside its request, or quoting text the record lacks, is dropped, and that a request stays under the gateway's prompt limit.
- `check_assistants.py` rule (6) holds the task to a SIP activity, a decision owner, CCSD rows inside the assistant's boundary, a cadence, a decision window, a review record, and a fallback. Its test rejects a task that may approve, one reading a row outside the boundary, one with no owner, one under a non-SIP activity, one with no review record, and one with no decision window.
- The output guard's citation rule for the alert-triage principal matches the `[rec:ID]` citations, so an answer with none is withheld.
