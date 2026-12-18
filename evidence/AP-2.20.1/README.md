# AP-2.20.1: Architecture-Change-to-Threat-Model Diffing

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

On each merge request to the program repository, the staleness check reads four kinds of fact at the merge request's base and head. Data flows come from the system description's flow table and the flow baseline. Interfaces come from each app's ingress, the API definitions, and the private endpoints. External connections come from the interconnection agreements, and each agent's tools and reach from the AI use cases. A configuration ties each fact to the register's applications by the terms that name them, and by each application's own interface files.

Each change to a modeled application, when the merge request leaves its model untouched, is recorded as a divergence with its kind and weight. A change to an application still pending is recorded for its model. The check reads the register and the models and never writes them. It already handles the register's two shapes: modeled entries with a gate date and model folder, and pending ones with a due date.

## Artifacts

| Artifact | Kind |
|---|---|
| [The staleness check](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/staleness.py), [its configuration](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/staleness.yaml), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/test_staleness.py) | Real, in this repository |
| [The pipeline template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/threat-model-staleness.gitlab-ci.yml) | Real, in this repository |
| [The Application Security Plan](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 2, Keeping models current | Real, in this repository |

## How It Was Verified

- The check passes its configuration against all 18 register applications, with every term and path matching today's sources.
- Its test, run on copies, finds a new external connection, an interface and a flow, and a modeled agent's new tool, and accepts the same changes when the model is updated.
- Each test case hashes the register and models before and after, and none is written.
