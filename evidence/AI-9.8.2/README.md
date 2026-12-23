# AI-9.8.2: Per-Model Disposal Asset Inventory

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-9.8](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Ingrid Solberg, ML Team lead |
| Approved by | [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

Each of the five model records in the inventory now carries a disposal list. It names resting places, dataset snapshots, embedding indexes, credentials and keys, log records, and the AI-BOM.

A first-party model's list must name every resting place the artifact register gives it. A hosted model names no weights and cites the vendor clause instead.

The ML Team lead reviews each list at the model's annual registry review, and the Assets schema lists the disposal attribute.

Items to confirm on a live system:
- That the Jira Assets model object type carries the disposal attribute.

## Artifacts

| Artifact | Kind |
|---|---|
| [The model inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/applications.yaml), disposal lists | Real, in this repository |
| [The Assets schema](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/assets-schema.yaml) | Real, in this repository |
| [The disposal check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_disposal.py) | Real, in this repository |
| [AISP Section 8](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#8-model-disposal), each model's disposal list | Real, in this repository |

## How It Was Verified

- The check confirms each list against the artifact register, the retrieval corpora, and the serving-path records.
- The test rejects a missing list, an omitted resting place, an unknown index, and a hosted model with weights.
