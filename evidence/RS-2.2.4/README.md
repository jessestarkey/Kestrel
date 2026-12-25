# RS-2.2.4: AI-Assisted Incident Timeline Reconstruction

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-10-22, on the demo clock |
| Story | [RS-2.2](https://github.com/jessestarkey/Kestrel/issues/1235) |
| Issue | [#1669](https://github.com/jessestarkey/Kestrel/issues/1669) |
| Performed by | Security Team, with the incident lead deciding each entry |
| Approved by | [CCB-2027-190](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-4 (partial) |

## What Was Done

`timeline.py` drafts a declared incident's timeline from the result sets preserved for it. Each preserved row becomes one record, so every event cites the row it came from. The assistant writes one entry per event, in time order, each quoting its row. An entry is verified only when its quote is in that row and its time is the time the row records. An entry that fails either test is kept as unverified, which the incident lead reads as a lead to check and never as a finding.

Each draft is filed in `timelines.yaml` with every entry pending. The incident lead confirms each entry onto the record's timeline or sets it aside within 7 days, and an unverified entry can never be confirmed. IRP Section 2 sets the procedure, and the analyst still builds the timeline from the workbench when the assistant is unavailable.

It runs as a new incident-timeline task of the alert triage assistant (AIUC-006), so it calls the foundation model through the AI gateway as the alert-triage principal. No new identity, use case, or gateway principal was added. The task has its own prompt, PRM-009, since its line form differs from the compliance review tasks'. The prompt carries the hardening the use case's tier requires, and its review and tests are recorded in the prompt register. The task enters use with the assistant service, so the record holds no runs yet.

## Artifacts

| Artifact | Kind |
|---|---|
| [The timeline script](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/timeline.py), [its record](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/timelines.yaml), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/test_timeline.py) | Real, in this repository |
| [The incident timeline prompt](https://github.com/jessestarkey/Kestrel/blob/main/infra/prompts/incident-timeline.md), PRM-009 in [the prompt register](https://github.com/jessestarkey/Kestrel/blob/main/infra/prompts/register.yaml) | Real, in this repository |
| [The task's entry under AIUC-006](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/use-cases.yaml) and [the charter's task table](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Governance-Charter#7-ai-assistance-in-security-functions) | Real, in this repository |
| [IRP Section 2](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#2-incident-classification-severity-and-escalation-triggers), drafting the timeline | Real, in this repository |
| A draft timeline for a declared incident | Notional, would exist in a live system |

## How It Was Verified

- The test confirms each preserved row is its own record and the request marks the data untrusted under the timeline prompt.
- It confirms an entry is verified only when its time and quote are in its row, and that an entry citing an absent row or giving no UTC time is unverified.
- It confirms the check refuses an unverified entry confirmed onto the record, an entry left pending past its window, a run naming no incident, and a run under another prompt.
- The assistant check confirms the task stays inside AIUC-006's scope, and the prompt check confirms PRM-009's hardening, review, and tests.
