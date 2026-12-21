# DA-1.5.3: Monitoring and Response Configuration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DA-1.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-4 (partial), SI-4(18) (partial), SC-7(24) (partial) |

## What Was Done

Each release path's enforcing component asks one decision library for every item. The library decides the path's label and pattern rules and takes the strictest action of the rules the item breaks. It logs the decision to Splunk with the rule IDs, the requester, and the nation, but never the content.

The partner API blocks a record whose releasability does not name the requesting nation, or that holds a program term. A zone release missing a required label is blocked. A push with a CUI marking outside the documentation paths is logged, and one with a program term warns. Splunk raises each block for the rule's notified owner and each warning a sender went past. Monitor-mode hits raise nothing, since the weekly DLP review reads them to measure each rule's false positive rate.

Items to confirm on a live system:
- That the decision log reaches Splunk from the application hosts under the data security source.

## Artifacts

| Artifact | Kind |
|---|---|
| [The DLP decision library](https://github.com/jessestarkey/Kestrel/blob/main/infra/dlp/decide.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/dlp/test_decide.py) | Real, in this repository |
| [The DLP detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/data-loss.yaml) and the data security source in [the source register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml) | Real, in this repository |
| The first blocked release and its owner's confirmation | Notional |

## How It Was Verified

The decision test runs twelve decisions across four paths, including a release to a nation the label does not name, a record missing its labels, and a marking in a documentation path. The Splunk checks confirm both detections render and every source they read is configured.
