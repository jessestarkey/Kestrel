# AI-10.1.3: AISP Periodic Review and Revision

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-11, on the demo clock |
| Story | [AI-10.1](https://github.com/jessestarkey/Kestrel/issues/956) |
| Issue | [#959](https://github.com/jessestarkey/Kestrel/issues/959) |
| Performed by | Ingrid Solberg, ML Team lead |
| Approved by | Marcus Oyelaran, ISSM, and the AI/ML Governance Review Board |
| Controls supported | SA-15 (partial) |

## What Was Done

The first annual review of the AISP was held, as review AISP-R-2028-1. The ML Team lead reviewed the whole plan with the ISSM and the review board, weighing all nine sections.

Four sections were revised, for platform model admission, model selection and the catalog, AI threat modeling, and experiment tracking. Five were unchanged, each with the reason it still holds. The revised plan goes to the Configuration Control Board as its next version.

The record also logs each event that met a revision trigger since approval, with the version or review that answered it.

## Artifacts

| Artifact | Kind |
|---|---|
| [The review record](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/aisp-reviews.yaml) | Real, in this repository |
| [The AISP Periodic Review and Revision section](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#periodic-review-and-revision) | Real, in this repository |

## How It Was Verified

- [The AISP review check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_aisp.py) fails if a review falls more than a year after the last, if a section is not weighed, or if a trigger event goes unanswered. It also fails if the record's triggers drift from the plan's. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check_aisp.py) breaks each rule once.
