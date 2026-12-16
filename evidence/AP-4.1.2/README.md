# AP-4.1.2: Non-Compliant Repository Remediation Workflow

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-01, on the demo clock |
| Story | [AP-4.1](https://github.com/jessestarkey/Kestrel/issues/620) |
| Issue | [#622](https://github.com/jessestarkey/Kestrel/issues/622) |
| Performed by | Platform Team, with the ISSM for exceptions |
| Approved by | Configuration Control Board, [CCB-2027-091](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-5 (partial) |

## What Was Done

When the scan finds a drifted repository, it opens an issue in that repository for the team that owns its subgroup. The issue lists each setting to restore and carries the branch-protection-drift label. The team restores the settings within five business days. The next scan updates the issue while drift remains and closes it once the repository conforms. A project in a subgroup no team owns is reported as unowned.

A repository that cannot conform holds an exception instead of leaving scope. Each exception names the rule, the reason, the compensating measure, and an expiry no more than 90 days out, and the ISSM approves it. An expired exception counts as drift. The first exception is the vendor SDK mirror in Fleet Operations, whose upstream commits are unsigned. Fleet Operations verifies the vendor's signed archive instead (Notional).

Items to confirm on a live system:
- That the ticket token, a Reporter, can open and close issues in every project.
- The first drift issue, opened and closed by the scan.

## Artifacts

| Artifact | Kind |
|---|---|
| [The branch protection standard](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/branch-protection.yaml), with its owners, ticket settings, and exceptions | Real, in this repository |
| [The scan](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/branch_protection_scan.py), which opens and closes the issues | Real, in this repository |
| [The ASP, version 1.11](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 5 | Real, in this repository |
| The Fleet Operations exception and the first drift issue | Notional |

## How It Was Verified

- `python infra/gitlab/check_branch_protection.py` fails an exception not approved by the ISSM, longer than 90 days, or expired on the demo clock.
- `python infra/pipeline/scripts/test_branch_protection_scan.py` covers opening, updating, and closing an issue, an exception, an expired exception, and an unowned project.
