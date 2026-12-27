# DE-1.3.8: AI-Assisted Detection Rule Drafting

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-09-24, on the demo clock |
| Story | [DE-1.3](https://github.com/jessestarkey/Kestrel/issues/1094) |
| Issue | [#1668](https://github.com/jessestarkey/Kestrel/issues/1668) |
| Performed by | Security Team, with the ISSM or an ISSO deciding each draft |
| Approved by | Configuration Control Board, [CCB-2027-189](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

An analyst may now send a threat intelligence report to the alert triage assistant's rule drafting task. The task returns draft rules, each quoting the report passage for the behavior it detects, with an event it must fire on and one it must stay quiet on. It runs as a task of AIUC-006 under a new prompt, PRM-008, so it calls the foundation model through the AI gateway as the alert-triage principal. No new identity, use case, or gateway principal was added.

`drafting.py` builds the request from the report's paragraphs, the indexes and sourcetypes Splunk collects, and the existing rules for each technique the report names. It marks a draft unverified when its quote is not in the report, or when the report does not give its technique. It does the same when its search reads an index Splunk does not collect, or writes anything. The ISSM or an ISSO accepts or rejects each draft within 14 days in `drafts.yaml`. An accepted draft enters the rule store only through a merge request and the deploy job's backtest, and the rule carries the draft's ID. The task enters use with the assistant service, so the record holds no runs yet.

## Artifacts

| Artifact | Kind |
|---|---|
| [The drafting script](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/drafting.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/test_drafting.py), and [its record](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/drafts.yaml) | Real, in this repository |
| [The rule drafting prompt](https://github.com/jessestarkey/Kestrel/blob/main/infra/prompts/rule-drafting.md), PRM-008 in [the prompt register](https://github.com/jessestarkey/Kestrel/blob/main/infra/prompts/register.yaml) | Real, in this repository |
| [The task's entry under AIUC-006](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/use-cases.yaml) and [the charter's task table](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Governance-Charter#7-ai-assistance-in-security-functions) | Real, in this repository |
| [CMP Section 11](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#11-traffic-inspection-tuning) | Real, in this repository |
| The first report's drafts and the decisions on them | Notional |

## How It Was Verified

- `test_drafting.py` confirms a draft with no event to stay quiet on, a quote absent from its record, a technique the report does not give, an unknown index, or a writing command is marked unverified.
- It also confirms `--check` fails a decision by someone other than the ISSM or an ISSO, a pending draft past 14 days, and an accepted draft with no merge request or rule.
- `infra/prompts/check.py` holds PRM-008 to its digest, its hardening phrases, and its use case. `check_assistants.py` rule (6) holds the task to a SIP activity, a decision owner, CCSD rows inside the boundary, a cadence, a decision window, a review record, and a fallback.
