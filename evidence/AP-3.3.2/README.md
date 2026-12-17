# AP-3.3.2: Automated STIG Compliance Scanning

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-07-18, on the demo clock |
| Story | [AP-3.3](https://github.com/jessestarkey/Kestrel/issues/603) |
| Issue | [#605](https://github.com/jessestarkey/Kestrel/issues/605) |
| Performed by | Mission teams and the ML Team, on Platform Team tooling |
| Approved by | Configuration Control Board, [CCB-2027-121](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-6(1) (partial) |

## What Was Done

DISA publishes no SCAP content for the ASD STIG, so the program evaluates it itself. On each release tag, [the scan job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/asd-stig.gitlab-ci.yml) runs [the scan](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/asd_stig_scan.py) against the mapping. A rule marked automated is judged from the SAST and DAST reports by CWE and from the runtime baseline result. Every other applicable rule is read from the owning team's review in STIG Manager.

The STIG Manager export is committed at `deploy/asd-stig-reviews.json` under code owner review, so the reviews the scan reads are themselves reviewed. A review counts only when it is submitted or accepted. An automated rule whose source report is missing falls back to its manual review rather than passing.

Each rule ends as not a finding, open, not reviewed, not applicable, or exempt under its deviation. The scan writes the result as a GitLab security report and can write automated reviews back to STIG Manager.

## Artifacts

| Artifact | Kind |
|---|---|
| [The scan](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/asd_stig_scan.py), [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_asd_stig_scan.py), and [the scan job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/asd-stig.gitlab-ci.yml) | Real, in this repository |
| A release's `gl-asd-stig-report.json`, and its team's reviews in STIG Manager | Notional, would exist in a live system |

## How It Was Verified

- The scan's test confirms each case decides as the mapping says. A CWE match opens a rule, a missing report falls back to review, and a draft review does not count. A deviation exempts only its projects, and an unreviewed rule is reported at its category.
