# AI-6.8.4: Optimization Event Registry Documentation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-6.8](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | ML Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

Each optimization event now has a record in the [optimization register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/optimization.yaml). It names the technique, the date, the operator, the rationale, the threat model review, the robustness re-derivation, the assessment decision and its digest, the approval, and the certification record.

[register_model.py](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/register_model.py) writes the event's ID, technique, and source version onto the optimized version's inventory entry, beside the registry digest. The record is kept for the model's life, and the ISSO and the review board may read it at any time. No model has been optimized yet, so the event list is empty.

## Artifacts

| Artifact | Kind |
|---|---|
| [The optimization event records](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/optimization.yaml) | Real, in this repository |
| [The inventory entry's optimization field](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/register_model.py) | Real, in this repository |
| Each event record | Notional, once a model is optimized |

## How It Was Verified

- The test passes a sound notional event dated in 2099, and rejects one with no operator, no certification, or a date after the clock.
- It rejects an unlisted technique with no board decision, and a registration script that drops the event.
