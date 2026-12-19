# AI-2.2.1: Labeling Source/Pipeline Trust Verification

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | STORY-PENDING |
| Issue | ISSUE-PENDING |
| Performed by | Data Team lead, with the ML Team lead |
| Approved by | Configuration Control Board, CCB-PENDING |
| Controls supported | SR-6 (partial) |

## What Was Done

The annotation source register names the three sources KESTREL accepts training labels from. These are the Data Team's cleared annotators, analyst corrections, and model corrections the IL6 enclave releases over F13. Each names its feed, its annotator population, and how a submission is authenticated: an Entra sign-in to CVAT or the workbench, or the IL6 release record.

KESTREL uses no outside labeling service. The register states the supplier criteria a future service would be assessed against through the catalog's request path. A source is active only when its feed is, so analyst and IL6 corrections wait for their Phase 2 feeds. The Data Team lead and the ML Team lead review the sources each year.

The IL6 enclave's owner confirmed that each model correction it releases carries a release record ID the transfer gateway can check (Notional delivery below).

## Artifacts

| Artifact | Kind |
|---|---|
| [The annotation source register](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/annotation-sources.yaml) | Real, in this repository |
| [The IL6 release record delivery](https://github.com/jessestarkey/Kestrel/blob/main/evidence/AI-2.2.1/delivery-il6-release-records.md) | Notional |
| CVAT single sign-on configuration in each zone | Notional, would exist in a live system |

## How It Was Verified

- [The training data check](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/check_training_data.py) fails a source with an unregistered feed, one accepted before its feed, one in an unregistered zone, an outside service not in the supplier register, and a review cadence other than annual. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/test_check_training_data.py) proves each.
