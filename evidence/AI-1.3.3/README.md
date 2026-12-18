# AI-1.3.3: Selection Justification Documentation and Approval

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-11, on the demo clock |
| Story | [AI-1.3](https://github.com/jessestarkey/Kestrel/issues/700) |
| Issue | [#703](https://github.com/jessestarkey/Kestrel/issues/703) |
| Performed by | Ingrid Solberg, ML Team lead |
| Approved by | AI/ML Governance Review Board, decision AIRB-2028-002 |
| Controls supported | SA-4 (partial) |

## What Was Done

Every model in the use case inventory is covered by a single selection record. Each record names the alternatives considered, the residual risks accepted with an owner for each, and the board decision that approved it at its version.

The board approved all four records in decision AIRB-2028-002, with quorum. A record is versioned with its model, so a replacement or a license change starts from the reasons the record gave.

## Artifacts

| Artifact | Kind |
|---|---|
| [The selection records page](https://github.com/jessestarkey/Kestrel/wiki/AI-Model-Selection-Records) | Real, in this repository |
| [The board decision](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/board.yaml) | Real, in this repository |
| The records in Confluence | Notional, would exist in a live system |

## How It Was Verified

- The selection check fails if a model has no record or two, if a residual risk has no owner, or if the record's version has no approving board decision with quorum.
