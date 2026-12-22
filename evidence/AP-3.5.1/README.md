# AP-3.5.1: Penetration Test Scoping and Scheduling

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-3.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (ISSM), with the penetration testing provider |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CA-8 (full), CA-8(1) (partial) |

## What Was Done

The ISSM scoped KESTREL's penetration testing under contract C28, so the PMO ISSE does not scope a check on their own design. The full test runs yearly and the external test every six months, and a listed major change schedules a test of what changed.

Every engagement's rules of engagement include production, credential theft and reuse, the key integrations, and the segmentation retest. They forbid denial of service and live aircraft. The first full test, PT-2029-01, is scheduled from 2029-02-05 to 2029-02-23, and the provider accepted its rules (Notional delivery below).

## Artifacts

| Artifact | Kind |
|---|---|
| [The penetration testing record](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/pentest.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/check.py) and [test](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/test_check.py) | Real, in this repository |
| [ASP Section 7](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#7-penetration-testing) | Real, in this repository |
| [The rules of engagement delivery](https://github.com/jessestarkey/Kestrel/blob/main/evidence/AP-3.5.1/delivery-rules-of-engagement.md) | Notional, labelled as such |

## How It Was Verified

- The check fails when the provider holds no contract with the rules of engagement clause, or someone other than the ISSM scopes.
- It fails when a cadence is longer than a year or six months, the first test starts after its due date, or a full test misses an area.
