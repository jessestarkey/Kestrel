# AP-5.2.1: STIG Finding Register and Ongoing ConMon POA&M Linkage

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-5.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CA-5 (partial) |

## What Was Done

The STIG finding register now lists each ASD STIG rule open or held under a deviation in each fielded release. Each entry carries its category, release, the date first seen, any deviation decision, and the POA&M item that owns it. The register is rebuilt from each fielded release's own scan results, and each closure is recorded as fixed or moved under a deviation.

An open finding binds to the POA&M item whose source is STIG and whose reference reads "<STIG ID> on <project path>". The check fails when an open finding has no such item, or when the item is already complete. The register is empty, since no first-party application is fielded yet.

## Artifacts

| Artifact | Kind |
|---|---|
| [The register](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/asd-stig/register.yaml), [its builder and check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/asd-stig/stig_tracking.py), and [their test](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/asd-stig/test_stig_tracking.py) | Real, in this repository |
| [The tracking rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/asd-stig/tracking.yaml) | Real, in this repository |
| [ASP, Section 5](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), STIG risk tracking | Real, in this repository |

## How It Was Verified

- The tracking test confirms a finding with no POA&M item fails, a fixed finding is closed as fixed, a deviation finding needs its decision, and the committed register passes.
