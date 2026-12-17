# GV-4.1.4: Use Case to Model Linkage

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING |
| Story | [GV-4.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Ruth Castellanos, chief engineer |
| Approved by | The AI/ML Governance Review Board, for the charter's Section 1, in [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PM-5 (partial) |

## What Was Done

Each use case now names the version of each model it runs on. A first-party model reads uncertified until Certification to Field registers a version, and then names that version's Assets record. A vendor model reads unregistered until it is registered under the charter's Section 6. Today all seven use cases run on uncertified or unregistered models, since no model has yet been certified to field.

The inventory check now holds the link in both directions. Each first-party model's record in the application inventory must list exactly the current use cases that name it, and each vendor model must be listed there. `impact.py` resolves any model or version to the use cases it affects, with each one's tier, sponsor, and board decision, highest tier first. The chief engineer runs it for every model change request and model incident.

## Artifacts

| Artifact | Kind |
|---|---|
| [`use-cases.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/use-cases.yaml), the `runs_on` links | Real, in this repository |
| [The use case inventory check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check.py), rule (9), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check.py) | Real, in this repository |
| [`impact.py`](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/impact.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_impact.py) | Real, in this repository |
| [The AI/ML Governance Charter](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Governance-Charter), Section 1, What is registered | Real, in this repository |
| The Assets version records each link will name once a model is certified | Notional |

## How It Was Verified

- The inventory check passes on 7 use cases and 5 models, and its test passes all 31 cases.
- The new cases reject a missing version link, another model's version record, a model the inventory does not link back, and a retired use case still linking versions.
- `python tools/ai/impact.py foundation` names the four use cases on the foundation model, the High mission-planning agent first.
