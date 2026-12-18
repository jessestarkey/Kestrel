# AP-2.20.2: Staleness Alerting and Re-Review Trigger

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-2.20](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Jordan Ellery, PMO ISSE, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-11(2) (partial) |

## What Was Done

An external connection or an agent tool weighs 3, an interface 2, and a data flow 1. When one application's divergences reach 3 in one merge request, the job fails and the merge waits until the owning team updates the model and the PMO ISSE reviews it. Below that, the divergences are listed for the next review. Each night, the check also opens a re-review item for every model whose last design gate review is more than 365 days old.

Each item names the model, its owning team from its intake record, and why it is due. It is written as a JSON artifact for import into Jira. Confluence's model, the only one in place, is next due on 2029-03-27.

## Artifacts

| Artifact | Kind |
|---|---|
| [The staleness check](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/staleness.py), [its configuration](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/staleness.yaml), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/test_staleness.py) | Real, in this repository |
| [The pipeline template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/threat-model-staleness.gitlab-ci.yml) | Real, in this repository |
| The re-review items imported to Jira | Notional, none yet due |

## How It Was Verified

- The check passes today, with no model past its interval.
- Its test opens an age item when the clock passes the interval, opens a divergence item at the threshold, and passes one flow under it.
- It also rejects a register application with no configuration, a term or path that matches nothing, and a category with no weight.
