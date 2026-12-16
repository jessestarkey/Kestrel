# DA-1.8.1: Media Marking and Labeling Procedures

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DA-1.8](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Fleet Operations |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | MP-1 (partial), MP-3 (partial) |

## What Was Done

Fleet Operations wrote the Media Protection Procedures. Removable media is prohibited except for three classes: aircraft mission storage modules, encrypted government media, and datalink key loaders. Each carries a CUI label with its handling caveat and the identifier its record uses.

No removable medium is exempt from marking inside a controlled area. Drives fixed inside equipment are exempt while installed, and are labeled CUI, AWAITING SANITIZATION before they leave the rack or station.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Media Protection Procedures](https://github.com/jessestarkey/Kestrel/wiki/Media-Protection-Procedures), Section 1 | Real, in this repository |
| [The media file](https://github.com/jessestarkey/Kestrel/blob/main/tools/media/media.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/media/check.py), [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/media/test_check.py), and [the page generator](https://github.com/jessestarkey/Kestrel/blob/main/tools/media/wiki.py) | Real, in this repository |
| Labels on issued media | Notional |

## How It Was Verified

- The check fails on a class whose marking does not read CUI or name its identifier, and on removed media with no CUI marking. Its test proves each.
- The label forms under the DoD CUI marking guidance are to be confirmed with the PSO.
