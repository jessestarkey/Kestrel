# AI-4.15.1: Automated AI-BOM Generation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-08-05, on the demo clock |
| Story | [AI-4.15](https://github.com/jessestarkey/Kestrel/issues/794) |
| Issue | [#795](https://github.com/jessestarkey/Kestrel/issues/795) |
| Performed by | ML Team, on Platform Team tooling |
| Approved by | Configuration Control Board, [CCB-2027-128](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SR-4 (partial), SR-4(1) (partial) |

## What Was Done

Each model version's AI-BOM is written from the run's own record by [the AI-BOM script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/ai_bom.py), as CycloneDX 1.6 JSON. It lists the data snapshots with their content hashes and payload vendor terms, the base checkpoint's digest, the pinned packages, and the image.

Hyperparameters, the run ID, and the definition and environment digests are recorded as kestrel: properties, since the format has no field for them.

The script hashes the weights itself and refuses a record naming other weights. It also refuses a snapshot with no hash or vendor terms, a base model with no digest, and a lock file with ranges.

## Artifacts

| Artifact | Kind |
|---|---|
| [The AI-BOM script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/ai_bom.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_ai_bom.py) | Real, in this repository |
| [The training template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/training.gitlab-ci.yml) | Real, in this repository |
| The AI-BOMs of the first certified models | Notional, would exist in a live system |

## How It Was Verified

- The AI-BOM test passes 23 cases, including every refusal above.
