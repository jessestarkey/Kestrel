# DA-1.9.1: DMP Development and Authoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DA-1.9](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Data Team lead |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-12 (partial) |

## What Was Done

The Data Team brought the Data Management Plan from its 0.1 draft to version 1.0. It holds the classification attributes, provenance, insider risk, rights management, and the retention, minimization, and encryption rules in one document.

Its retention and minimization tables are generated from a checked file, so the plan and the schedule cannot differ. Its approval, storage, distribution, and modification rights follow the other governing plans.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Data Management Plan](https://github.com/jessestarkey/Kestrel/wiki/Data-Management-Plan) | Real, in this repository |
| [The DMP file](https://github.com/jessestarkey/Kestrel/blob/main/tools/dmp/dmp.yaml) and [the page generator](https://github.com/jessestarkey/Kestrel/blob/main/tools/dmp/wiki.py) | Real, in this repository |
| The DMP in Confluence | Notional |

## How It Was Verified

- The page generator's check fails if the plan's tables differ from the file.
