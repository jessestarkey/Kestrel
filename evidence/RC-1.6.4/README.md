# RC-1.6.4: Backup/DR Posture Dashboard

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RC-1.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Security Team for the Splunk configuration |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CA-7 (partial) |

## What Was Done

One Splunk view now shows KESTREL's backup and recovery posture, keyed to recovery objective. It shows each objective's job success rate over the last week, and the age of each job's last good copy against its objective's recovery point. It also shows open failed health checks, and every open coverage, strategy, and redundancy gap with its owner and due date.

The view reports what other records decide and changes none of them. Two new lookups feed it, both generated from the registers. One holds each objective's recovery point from the business impact analysis. The other holds every open gap from the coverage gaps, the strategy gaps, and the redundancy register.

A map of what KESTREL cannot recover would help an adversary. So the render now writes access metadata for any dashboard that names its readers, and this view opens only to the Security Team's and the CSSP's readers and Splunk's administrators. Contingency Plan Section 4 describes the view and who may open it.

Items to confirm on a live system:
- That a Splunk account outside the reader roles cannot open the view, owned by the Security Team, by 2029-01-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The dashboard](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/dashboards/backup-posture.yaml) | Real, in this repository |
| [The view renderer](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/views.py), with its two new lookups and reader metadata | Real, in this repository |
| [The view check](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/check_views.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/test_check_views.py) | Real, in this repository |
| [The Contingency Plan](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan), Section 4 | Real, in this repository |

## How It Was Verified

- The view check fails if the dashboard loses its job success, copy age, health check, or gap panels, or if any lookup it reads is undefined.
- It fails if the dashboard opens to every role or names no readers.
- Its test rejects 14 broken copies, and the render's check confirms every rendered file matches the YAML.
