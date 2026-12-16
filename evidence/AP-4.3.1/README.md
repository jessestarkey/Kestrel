# AP-4.3.1: Approval/Review Event Capture and Immutable Logging

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-01, on the demo clock |
| Story | [AP-4.3](https://github.com/jessestarkey/Kestrel/issues/627) |
| Issue | [#628](https://github.com/jessestarkey/Kestrel/issues/628) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-091](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-12 (partial), AU-9(3) (partial) |

## What Was Done

GitLab already streamed the KESTREL group's audit events to Splunk's HTTP Event Collector. That stream carries every approval rule change, approval policy bypass, protected branch change, and push rule change. Splunk's application index hashes each batch it writes, and no Platform Team group holds a Splunk role that could change a record. This work confirmed that path and added the detections the design asks for.

Splunk now raises a finding on a bypassed approval policy or branch protection, a merge with a policy violation or a dismissed policy, and a change to the central policy. It also raises one when the audit stream's destination changes or no events arrive in a day. A check ties the stream, the index's hashing, the Splunk roles, and the detections together.

Items to confirm on a live system:
- The audit event names for an approval and an unapproval, since GitLab documents the approval event as streamed only, and no unapproval event was found.
- That a bypass event reaches Splunk with its justification.

## Artifacts

| Artifact | Kind |
|---|---|
| [The audit stream](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/audit-streaming.yaml) | Real, in this repository |
| [The Splunk detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/pipeline-governance.yaml) | Real, in this repository |
| [The approval record check](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/check_merge_audit.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/test_check_merge_audit.py) | Real, in this repository |
| [The ASP, version 1.11](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 5 | Real, in this repository |
| The first day of approval events in Splunk | Notional |

## How It Was Verified

- `python infra/gitlab/check_merge_audit.py` passes: the stream lands in a hashed index, the Platform Team holds no Splunk role that changes records, and each detection is present.
- `python infra/splunk/check.py` passes.
