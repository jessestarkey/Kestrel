# CO-1.3.5: AI-Assisted Evidence-to-Control Mapping

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [CO-1.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the ISSOs deciding each proposal |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

`mapping.py` collects each evidence record filed since the last run, with the controls it is already tagged to, and the cycle's controls the completeness report finds with no current evidence. It sends them to the compliance review assistant in batches, and records each verified proposal, a control a record demonstrates with a quoted passage, in `mapping.yaml` as pending. An ISSO accepts or rejects every proposal within 30 days. An accepted proposal names the change that adds its control to the record's tags, and the check fails one whose control the record still lacks. The assistant never judges whether a control is satisfied. Continuous Monitoring Plan Section 4 sets the procedure.

It runs as a task of the alert triage assistant (AIUC-006), so it calls the foundation model through the AI gateway as the alert-triage principal, under the KESTREL AI Alert Triage Arc managed identity. No new identity, use case, or gateway principal was added. The record text goes to the model between untrusted-data markers, under the compliance review prompt, PRM-007. Each answer line must cite a record that was in its request and quote a passage that appears in that record, and a line that fails either test is dropped before anyone reads it. The task enters use with the assistant service, so the review record holds no runs yet.

## Artifacts

| Artifact | Kind |
|---|---|
| [The mapping script](https://github.com/jessestarkey/Kestrel/blob/main/tools/evidence/mapping.py) and [its review record](https://github.com/jessestarkey/Kestrel/blob/main/tools/evidence/mapping.yaml) | Real, in this repository |
| [The shared review module](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/review_assist.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_review_assist.py) | Real, in this repository |
| [The compliance review prompt](https://github.com/jessestarkey/Kestrel/blob/main/infra/prompts/compliance-review.md), PRM-007 in [the prompt register](https://github.com/jessestarkey/Kestrel/blob/main/infra/prompts/register.yaml) | Real, in this repository |
| [The task's entry under AIUC-006](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/use-cases.yaml) and [the charter's task table](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Governance-Charter#7-ai-assistance-in-security-functions) | Real, in this repository |
| [Continuous Monitoring Plan Section 4](https://github.com/jessestarkey/Kestrel/wiki/Continuous-Monitoring-Plan#4-monitoring-and-assessment-procedures) | Real, in this repository |
| The first run's proposals and an ISSO's decisions | Notional |

## How It Was Verified

- `mapping.py --plan` builds the requests from the real evidence repository, 51 records in 4 requests, each under the gateway's limit.
- `mapping.py --check` holds each run to a named task, prompt version, and model version, each proposal to a cited record and quote, and each decision to an ISSO with an appointment in force. A pending proposal older than 30 days fails.
- `review_assist.py`'s test confirms a line citing a record outside its request, or quoting text the record lacks, is dropped, and that a request stays under the gateway's prompt limit.
- `check_assistants.py` rule (6) holds the task to a SIP activity, a decision owner, CCSD rows inside the assistant's boundary, a cadence, a decision window, a review record, and a fallback. Its test rejects a task that may approve, one reading a row outside the boundary, one with no owner, one under a non-SIP activity, one with no review record, and one with no decision window.
- The output guard's citation rule for the alert-triage principal matches the `[rec:ID]` citations, so an answer with none is withheld.
