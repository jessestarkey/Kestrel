# AI-1.3.2: Model Risk Assessment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-11, on the demo clock |
| Story | [AI-1.3](https://github.com/jessestarkey/Kestrel/issues/700) |
| Issue | [#702](https://github.com/jessestarkey/Kestrel/issues/702) |
| Performed by | Ingrid Solberg, ML Team lead |
| Approved by | AI/ML Governance Review Board, decision AIRB-2028-002 |
| Controls supported | RA-3(1) (partial), SR-6 (partial) |

## What Was Done

Each of KESTREL's four model selections now has a risk assessment of every shortlisted candidate. The assessment covers supply chain exposure, license terms and what they impose on a derived model, and what the producer attests to about its training corpus.

Ten candidates were weighed. Ultralytics YOLO was not shortlisted, since its AGPL-3.0 license would put source obligations on models fielded to partners. Text-embedding-3-large was set aside for regional availability, and an open-weight language model for the SADD's foundation model rule.

## Artifacts

| Artifact | Kind |
|---|---|
| [The selection records](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/selections.yaml) | Real, in this repository |
| [The selection records page](https://github.com/jessestarkey/Kestrel/wiki/AI-Model-Selection-Records) | Real, in this repository |

## How It Was Verified

- The selection check fails if a candidate skips a criterion, if a candidate not shortlisted gives no reason, or if a shortlisted one lacks its supply chain, license, and corpus assessment. It also fails if a selection is not an approved catalog entry the covered models rely on. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check_selection.py) breaks each rule once.
