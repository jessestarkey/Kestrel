# NE-3.7.4: Exposure Finding Remediation Tracking

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-3.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-5(4) |

## What Was Done

Every exposure finding is tracked from discovery to closure in the service desk's EXPO project. The intake job gives each finding a stable key, so a finding seen again opens no second ticket. A new ticket names the owning team as its component, carries the finding's class and VPMP tier as labels, and is due on that tier's deadline from the day the finding was first seen.

The attack surface register sets each class's owner and tier, and its check confirms each tier exists in the VPMP's tier table:

| Class | Tier | Owner |
|---|---|---|
| Leaked credential | 3-day-triage, revoked within 24 hours | Security Team |
| Unregistered service on a public address | 3-day | Platform Team |
| Unrecorded asset, certificate outside DoD PKI, or subscription outside the landing zone | 14-day | Platform Team |

These tickets sit in their own project rather than the VULN project, because the hourly tiering job would otherwise re-tier them by CVE inputs they do not have. Each hour the intake job labels any open ticket past its due date as overdue and comments for the ISSM. An overdue finding then needs an exception under VPMP Section 5 and a POA&M item, as any missed deadline does. VPMP Section 1 now records the exposure classes and their tiers.

Items to confirm on a live system:
- The EXPO project exists in the service desk with a component for each owning team, and the job's account may create, label, and comment, owned by the Security Team, by 2028-10-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The attack surface register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/attack-surface.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_attack_surface.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_attack_surface.py) | Real, in this repository |
| [The intake job](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/exposure.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_exposure.py) | Real, in this repository |
| [VPMP, Section 1](https://github.com/jessestarkey/Kestrel/wiki/Vulnerability-and-Patch-Management-Plan#1-remediation-timeframes-by-asset-class) | Real, in this repository |
| The EXPO tickets and their escalations | Notional, would exist in a live system |

## How It Was Verified

- The intake job's test confirms a leaked credential is due in 3 days and an unrecorded asset in 14, and that only a ticket past its due date and not yet labeled is escalated.
- The attack surface check's test rejects a class on a tier the VPMP lacks, a class with no SIP team, and a register with no escalation.
