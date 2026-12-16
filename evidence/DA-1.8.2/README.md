# DA-1.8.2: Removable Media Handling and Transport Controls

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DA-1.8](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Fleet Operations, with the Data Team and IT Operations |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | MP-2 (partial), MP-4 (partial), MP-5 (partial), MP-5(3) (partial), MP-7 (partial) |

## What Was Done

Each permitted class names its issuer, custodian, accountability record, container, storage, and the only components that may read it. Mission storage modules move with a named custodian in sealed containers, and key loaders move and are stored under two-person control.

Only the media intake station reads removable media on the IT side, matching CMP Section 7. Removed drives stay under these rules until they are purged, destroyed, or zeroized with the DMP's methods, from Phase 2 with the decommissioning procedures.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Media Protection Procedures](https://github.com/jessestarkey/Kestrel/wiki/Media-Protection-Procedures), Section 2 | Real, in this repository |
| [The media file](https://github.com/jessestarkey/Kestrel/blob/main/tools/media/media.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/media/check.py) | Real, in this repository |
| Custody logs in Jira Service Management Assets | Notional |

## How It Was Verified

- The check fails on a reader the system description does not list, an IT reader other than the media intake station, or a CMP that no longer blocks removable storage.
- It fails when a key loader class is not under two-person control, and when removed media is sanitized by a method short of Purge. Its test proves each.
