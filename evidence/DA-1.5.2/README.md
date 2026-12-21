# DA-1.5.2: Insider Risk Behavioral Analytics

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DA-1.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the PSO and program counsel |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-2(12) (partial) |

## What Was Done

Each identity's data access is scored each day against its own 30-day history and against its peers, the other identities reading the same zone. Five indicators add to the score: bulk reads, reads far above peers, off-hours reads, refused requests, and DLP warnings or blocks. A score of 60 or more is a lead for the Security Team lead, who refers it to the PSO.

The score is not raised as an Enterprise Security finding, since every analyst would see it. It is shown only in the insider risk view, which opens only to the reviewers' role. DMP Section 3 states the scope, the one-year retention, the threshold, and the three people who may see a score.

Items to confirm on a live system:
- That the kestrel_insider_risk Splunk role exists and is mapped from an Entra group holding only the Security Team lead, the ISSM, and the PSO.
- That the weights and threshold are tuned in the weekly detection review once 30 days of scores exist.

## Artifacts

| Artifact | Kind |
|---|---|
| [The insider risk scoring register](https://github.com/jessestarkey/Kestrel/blob/main/infra/dlp/insider-risk.yaml) and [the insider risk view](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/dashboards/insider-risk.yaml) | Real, in this repository |
| [The DMP](https://github.com/jessestarkey/Kestrel/wiki/Data-Management-Plan), Section 3 | Real, in this repository |
| The first month of scores and the referrals made from them | Notional |

## How It Was Verified

The check holds the view's scoring to each indicator's weight and the threshold, the view's readers to admin and the reviewers' role, and DMP Section 3 to the retention, reviewers, and threshold. The Splunk view check confirms every lookup and index the view reads is defined.
