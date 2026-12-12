# AI-1.4.1: AI Component Vetting Criteria and Catalog Publication

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-15, on the demo clock |
| Story | [AI-1.4](https://github.com/jessestarkey/Kestrel/issues/704) |
| Issue | [#705](https://github.com/jessestarkey/Kestrel/issues/705) |
| Performed by | Ingrid Solberg, ML Team lead |
| Approved by | AI/ML Governance Review Board, decision AIRB-2028-001 |
| Controls supported | SA-15 (partial) |

## What Was Done

KESTREL now has a published, approved AI component catalog. Its vetting criteria for model checkpoints, datasets, libraries, and guardrail models or registries are AISP Section 2's, word for word. Each entry records its publisher, source, and version, its evidence against its category's criteria, and the board decision that approved it.

The ML Team lead brought the first ten entries to the review board on 2028-01-14, covering every component the seven use cases already rely on. The board approved them on 2028-01-15 in decision AIRB-2028-001, with quorum. No guardrail model is approved yet, and the catalog says so.

The detection checkpoint ships from its publisher as a pickle. Its entry requires a ModelScan result before it is converted to safetensors, and only the converted copy is used. Program counsel cleared its COCO-trained weights for derived models only.

## Artifacts

| Artifact | Kind |
|---|---|
| [The catalog](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/catalog.yaml) | Real, in this repository |
| [The catalog page](https://github.com/jessestarkey/Kestrel/wiki/AI-Component-Catalog) | Real, in this repository |
| [The board's catalog decision](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/board.yaml) | Real, in this repository |
| [AISP version 1.2](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#2-model-selection-component-vetting-and-third-party-api-governance), Section 2 | Real, in this repository |
| The catalog's Confluence page and its link from Artifactory's model registry | Notional, would exist in a live system |

## How It Was Verified

- [The catalog check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_catalog.py) fails if a category's criteria drift from AISP Section 2 or an entry lacks evidence for any of them. It also fails if an entry lacks a board decision approving it, or if any model in use relies on an entry that is not approved. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check_catalog.py) breaks each rule once.
- The board check fails if a catalog decision lacked quorum, came after its turnaround, or names no entries.
- Both run in the Validate infrastructure workflow.
