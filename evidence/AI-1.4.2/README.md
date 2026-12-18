# AI-1.4.2: ISSE Ownership and Review Cadence

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | STORY-PENDING |
| Issue | ISSUE-PENDING |
| Performed by | Ingrid Solberg, ML Team lead |
| Approved by | Configuration Control Board, CCB-PENDING |
| Controls supported | SA-15 (partial) |

## What Was Done

The ML Team lead now owns the whole catalog, every category alike, as the SADD tailors the SABER's ISSE owner for KESTREL. The catalog is reviewed each year, and within ten business days of a red team finding, a vulnerability disclosure, a supply chain incident, or maintainer abandonment that touches a listed item.

Each review is recorded as a board catalog decision. The publication review of 2028-01-15 is the first, and no trigger event has touched a listed item since.

## Artifacts

| Artifact | Kind |
|---|---|
| [The catalog review block and log](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/catalog.yaml) | Real, in this repository |
| [AISP Section 2](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#2-model-selection-component-vetting-and-third-party-api-governance) | Real, in this repository |

## How It Was Verified

- [The catalog check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_catalog.py) fails if another position owns the catalog, if no review fell in the last year, or if a trigger event has no review within ten business days. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check_catalog.py) breaks each rule once.
