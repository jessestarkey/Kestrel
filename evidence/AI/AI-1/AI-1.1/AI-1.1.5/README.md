# AI-1.1.5: Platform Model Intake and Expiry

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-11, on the demo clock |
| Story | [AI-1.1](https://github.com/jessestarkey/Kestrel/issues/691) |
| Issue | [#1080](https://github.com/jessestarkey/Kestrel/issues/1080) |
| Performed by | Ingrid Solberg, ML Team lead |
| Approved by | Configuration Control Board, [CCB-2027-135](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-3 (partial) |

## What Was Done

A model adopted before any use case now has an intake path and an expiry. It enters through the same intake request, naming the model instead of a use case, and the board admits it as a platform model.

Its provisional tier is the highest its likely uses could reach. It is held to experimentation in ML Dev/Test, with no ML Prod deployment. Its removal review falls no more than 180 days after admission, and the inventory check fails once that date passes without a board review.

KESTREL holds no platform model today, since every model in use has a use case. The rules are proved by the inventory test.

## Artifacts

| Artifact | Kind |
|---|---|
| [The use case inventory check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check.py) | Real, in this repository |
| [AISP Section 1](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#1-use-case-intake-and-privacy-requirements) | Real, in this repository |

## How It Was Verified

- [The inventory test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check.py) proves the check fails a platform model tiered below its likely uses, with no likely uses, not held to experimentation, or with its removal review more than 180 days out. A sound platform model passes.
