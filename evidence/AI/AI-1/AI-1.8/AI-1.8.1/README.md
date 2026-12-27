# AI-1.8.1: OT-Adjacent AI Prohibited Use Case Policy

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-12-13, on the demo clock |
| Story | [AI-1.8](https://github.com/jessestarkey/Kestrel/issues/719) |
| Issue | [#720](https://github.com/jessestarkey/Kestrel/issues/720) |
| Performed by | Program Office (chief engineer), with the AI/ML Governance Review Board |
| Approved by | Configuration Control Board, [CCB-2027-156](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None directly, since the board's review workflow enforces it |

## What Was Done

The charter's Section 4 already listed five prohibited use cases. They now sit in the OT governance register as the board's standing rejection criteria, which the board approved in AIRB-2028-004. The list covers a model commanding an aircraft and targeting without an analyst's judgment. It also covers any agent path to a station other than the approval queue, any change to station, launcher, or datalink settings, and loading keys, firmware, or models onto fleet equipment.

Each entry names what would match it. Two match on the intake answers in the use case inventory, so a check fails if any live use case matches them. The other three match on the boundary, so the path check under AI/OT Boundary Isolation Architecture rejects them. None of the seven use cases matches any entry.

The list reaches the people it binds through three existing role-based curricula: Operating and Maintaining KESTREL's Aircraft and Stations, Building and Operating KESTREL's Models and Data, and Secure Development on the KESTREL Pipeline. The board reviews it each year.

## Artifacts

| Artifact | Kind |
|---|---|
| [The OT governance register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/ot-governance.yaml), prohibited section, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_ot.py), with its test | Real, in this repository |
| [The board's decision record](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/board.yaml), AIRB-2028-004 | Real, in this repository |
| [AI/ML Governance Charter, Section 4](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Governance-Charter#4-aiml-governance-review-board) | Real, in this repository |

## How It Was Verified

- The check confirms the charter lists the register's entries in order, the board approved the list, and every curriculum named exists in the training register.
- It confirms no live use case matches a prohibited entry, and its test rejects a criterion every flight use case would match.
- The board check still passes with the new policy decision.
