# AI-9.3.2: Unauthorized Retraining Pipeline Change Detection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [AI-9.3](https://github.com/jessestarkey/Kestrel/issues/932) |
| Issue | [#934](https://github.com/jessestarkey/Kestrel/issues/934) |
| Performed by | ML Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-164](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-6(2) (partial) |

## What Was Done

An unaccounted difference fails the integrity job, names the identity and client the activity log shows behind it, and disables the workspace schedule. A running cycle is never stopped. The next cycle's first step is the integrity gate, which refuses while any difference has no disposition.

[Two detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/retraining-pipeline.yaml) raise the failed job, and any schedule or datastore write by an identity other than the ML runner, with the client application it used. The ISSO reviews the weekly count as a measure of how often the reviewed path is bypassed.

Items to confirm on a live system:
- Which application IDs in the activity log claims are the studio, the CLI, and the SDK.

## Artifacts

| Artifact | Kind |
|---|---|
| [The comparison script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/retraining_integrity.py), its gate | Real, in this repository |
| [The retraining template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/retraining.gitlab-ci.yml), the schedule suspension | Real, in this repository |
| [The detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/retraining-pipeline.yaml) | Real, in this repository |

## How It Was Verified

- The script test confirms an approved request accounts for a difference and an unapproved one does not, and the gate holds an undispositioned difference and releases a dispositioned one.
- The Splunk render and check confirm the detections and the kept job events.
