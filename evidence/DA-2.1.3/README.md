# DA-2.1.3: Encryption Compliance Scanning

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DA-2.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Data Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None of its own, since the scan verifies the enforcement activity's claim |

## What Was Done

A daily scan reads only object headers and the column settings. It confirms each labeled record sits under the key its label requires. A record that is unlabeled, in plaintext, or under the wrong key is a finding.

Records written after enforcement began are enforcement failures, and older ones form a remediation backlog. The scan runs as the read-only catalog identity, and its results reach Splunk under the data security source.

Items to confirm on a live system:
- That a HEAD request on an SSE-C object returns its key fingerprint without the key.

## Artifacts

| Artifact | Kind |
|---|---|
| [The encryption compliance scan](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/encryption_scan.py) | Real, in this repository |
| The first daily scan's results | Notional |

## How It Was Verified

The mapping check confirms the scan identity holds only list and head permissions and that its output is a configured Splunk input. The scan's own test cases cover backlog, enforcement failure, unlabeled, plaintext, and column mismatch.
