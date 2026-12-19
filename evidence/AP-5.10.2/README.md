# AP-5.10.2: Reported Finding Triage and Disposition Workflow

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-5.10](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-5(11) (full) |

## What Was Done

The Security Team now validates each report DC3 relays against the fielded system within 3 business days and rates it on the VPMP's tiers, the same scale as every other finding. Every report gets one of five dispositions: confirmed, duplicate, not reproducible, out of scope, or not a vulnerability. Each disposition is written and sent back through DC3, duplicates and rejections included.

A confirmed finding enters the VPMP's remediation tickets on the same terms as a scanner or penetration test finding, and the POA&M if it misses its deadline. The program record lists every relayed report, and the check holds each to these terms. None has arrived.

## Artifacts

| Artifact | Kind |
|---|---|
| [The program record's triage terms and report list](https://github.com/jessestarkey/Kestrel/blob/main/infra/vdp/program.yaml), with [the check](https://github.com/jessestarkey/Kestrel/blob/main/infra/vdp/check.py) and its test | Real, in this repository |
| [ASP, Section 6](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#6-runtime-protection-and-vulnerability-disclosure) | Real, in this repository |
| The Vulnerability Disclosure Reports queue in Jira Service Management | Notional, would exist in a live system |

## How It Was Verified

- The check confirms the queue is named, owned, and monitored, the triage window is stated, reports are rated on the VPMP, and every report was validated in the window with a listed and written disposition. A confirmed report carries its VPMP tier and its remediation ticket.
- Its test first proves a valid report passes, then rejects a queue nobody monitors, reports rated off the VPMP, a report validated late, one with no written disposition, and a confirmed report with no tier.
