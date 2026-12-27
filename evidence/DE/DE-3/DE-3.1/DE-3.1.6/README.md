# DE-3.1.6: AI-Powered Analysis Integration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-09-24, on the demo clock |
| Story | [DE-3.1](https://github.com/jessestarkey/Kestrel/issues/1177) |
| Issue | [#1183](https://github.com/jessestarkey/Kestrel/issues/1183) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-2027-189](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-6(1) |

## What Was Done

The alert triage assistant is now a step in the triage path. The critical, high, and medium playbooks end with a `summarize` action, after the triage request opens, and the automation register's `ai_triage` block sets what the step may do. It summarizes the finding and its attached events, correlates the other findings the playbooks joined to the same record, and recommends one search the analyst could run next. Low and informational findings get no summary, since they are reviewed in bulk.

`triage.py` builds the request from the finding's container. It drops any field whose name or value looks like a credential or key before sending, and puts the rest between untrusted-data markers under the alert triage prompt, PRM-001. It calls the foundation model through the AI gateway as the alert-triage principal, so no new identity or gateway principal was added. The answer passes through `citations.py`, which marks a claim with no cited event as unverified. The service then removes any line that recommends a decision the analyst keeps, and lists each cited event with its SOAR artifact, so the analyst can open the record behind a claim.

The step stays shut until the assistant is in use and AIUC-006 holds a certified Certification to Field record. No such record exists, so every call returns not-in-use today, and the analyst triages unaided under IRP Section 2.

## Artifacts

| Artifact | Kind |
|---|---|
| [The triage service](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/triage.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/test_triage.py) | Real, in this repository |
| [The automation register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/automation.yaml)'s `summarize` action and `ai_triage` block | Real, in this repository |
| [The automation check](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/check_automation.py), rule (7), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/test_check_automation.py) | Real, in this repository |
| [AIUC-006's scope](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/use-cases.yaml) and [the charter's Section 7](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Governance-Charter#7-ai-assistance-in-security-functions) | Real, in this repository |
| A summary attached to a live finding, and the analyst's disposition of it | Notional |

## How It Was Verified

- `test_triage.py` confirms the step refuses to run without in-use status and a certified record, drops credential fields and key values, keeps the request under the gateway's prompt limit, and removes decision lines from the answer.
- It also confirms every cited event appears in the source list with its artifact, and that a withheld answer leaves the analyst on the fallback.
- `check_automation.py` rule (7) holds the step to an approved use case with an assistant scope, a registered prompt, and an existing service. Its scope must be summarize, correlate, and recommend only, and it must come after the ticket action. It also refuses a low-severity playbook that summarizes, and an in-use scope with no certified record.
- `check_assistants.py`, `check_outputs.py`, and `check_vendor_apis.py` pass with the widened scope.
