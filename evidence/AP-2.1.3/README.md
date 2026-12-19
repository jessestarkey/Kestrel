# AP-2.1.3: Developer Real-Time Finding Triage Workflow

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-2.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (Priya Raman, ISSO) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None of its own, since editor dismissals feed the SAST tuning baseline and the pipeline scan stays the gate |

## What Was Done

A developer settles each inline finding as fixed, false positive, or not applicable. A dismissal is recorded in the project's .kestrel/ide-dismissals.yaml with the rule, the file, the developer, and the reason, rather than in a code comment or the plugin's own settings. The plugin's rule settings apply to the whole editor rather than the project, so the program keeps the record in the repository.

A merge request job reads the record whenever it changes, and fails an entry with an unknown rule, an unknown disposition, or no reason. Each quarter, the Security Team runs its report mode and reviews for the SAST baseline every rule that three or more developers dismissed. The workflow stops at disposition, since a significant finding resurfaces in the gated pipeline scan.

## Artifacts

| Artifact | Kind |
|---|---|
| [The dismissal job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/ide_dismissals.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_ide_dismissals.py) | Real, in this repository |
| [The SAST template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/sast.gitlab-ci.yml), with the ide-dismissals job | Real, in this repository |
| [The IDE plugin register](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/ide/plugins.yaml), triage section | Real, in this repository |
| The [ASP](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 3, settling an inline finding | Real, in this repository |
| Each project's dismissal record | Notional, written as developers dismiss findings |

## How It Was Verified

- The dismissal job's test passes 10 cases, among them an entry with no reason, an unknown disposition, a malformed rule key, and a report that names a rule only at the threshold.
- The IDE check confirms the job's dispositions and threshold match the register.
