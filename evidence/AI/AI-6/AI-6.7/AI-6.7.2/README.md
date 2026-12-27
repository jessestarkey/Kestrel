# AI-6.7.2: Model Inventory Record Enrichment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [AI-6.7](https://github.com/jessestarkey/Kestrel/issues/854) |
| Issue | [#856](https://github.com/jessestarkey/Kestrel/issues/856) |
| Performed by | ML Team |
| Approved by | Configuration Control Board, [CCB-2027-164](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-8 (partial) |

## What Was Done

Every model record now carries four values beyond its shared fields, each resolved to the taxonomy that defines it. The accountable owner is a named person, never a team. Classification is recorded twice, for the training corpus and for the inference inputs, from the tag taxonomy.

The publisher is the Approved AI Component Catalog entry the model derives from, so the detection models name the torchvision checkpoint and the hosted models their Azure OpenAI entries. A hosted model's corpus is publisher-held, since KESTREL never held it. Mission criticality stays the highest rating AISP Section 1 gives the model's use cases.

The ML Team lead updates these values on any change rather than on a schedule, and dates each change in the record. The Assets schema now lists the model attributes, and the certification gate refuses a record missing any of them.

## Artifacts

| Artifact | Kind |
|---|---|
| [The model records](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/applications.yaml), enrichment fields | Real, in this repository |
| [The Assets schema](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/assets-schema.yaml), model attributes | Real, in this repository |
| [The model check](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/check_models.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/test_check_models.py) | Real, in this repository |

## How It Was Verified

- The check confirms each owner names a person, both classifications are tag values, and each publisher is an approved catalog model entry that names the model.
- The test rejects 16 broken copies, including a team as owner, a single classification, a publisher outside the catalog, and future dates.
