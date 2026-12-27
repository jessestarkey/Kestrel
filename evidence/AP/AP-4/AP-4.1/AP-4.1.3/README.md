# AP-4.1.3: Branch Protection Compliance Reporting

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-07-18, on the demo clock |
| Story | [AP-4.1](https://github.com/jessestarkey/Kestrel/issues/620) |
| Issue | [#623](https://github.com/jessestarkey/Kestrel/issues/623) |
| Performed by | Platform Team, reporting to the PMO ISSE |
| Approved by | Configuration Control Board, [CCB-2027-121](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since the outcome's CM-5 claims rest on the enforcement and the daily scan |

## What Was Done

A second schedule in the governance pipeline runs on the first of each month. Its job reads the previous month's daily `branch-protection-scan` reports from their artifacts, with the read-only governance token. [The report script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/branch_protection_monthly.py) then writes the month's compliance report in JSON and Markdown.

The report lists each repository as conforming, deviating, or under exception on the month's last scan. Each open deviation carries its start date and its age in days. It also lists the repositories that drifted and were restored, with how many scans found them deviating, each exception's expiry, and the conformance share for each day.

A day with no scan is listed as a gap in the evidence, not counted as a pass. The report is kept for three years, as evidence that the protection held across each assessment period.

## Artifacts

| Artifact | Kind |
|---|---|
| [The report script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/branch_protection_monthly.py), [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_branch_protection_monthly.py), and the monthly job in [the governance template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/governance-scans.gitlab-ci.yml) | Real, in this repository |
| Rule (8) of [the branch protection check](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/check_branch_protection.py) | Real, in this repository |
| The monthly schedule in the infrastructure project, and each month's report | Notional, would exist in a live system |

## How It Was Verified

- The test feeds the script 28 synthetic daily reports for one month with two days missing. It confirms 14 properties, such as each deviation's age, the repository that drifted and was restored, the exception's expiry, and the listed gap.
- The branch protection check confirms the monthly job runs only on its own schedule, reads this project's daily scans, keeps its report for three years, and that the ASP names it.
