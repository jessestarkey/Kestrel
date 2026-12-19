# DA-1.7.1: De-Identification Technique Application for Release Datasets

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DA-1.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (privacy officer) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-19 (partial), SI-19(3) (partial), SI-19(4) (partial) |

## What Was Done

KESTREL releases no datasets today, so this work decided every classification tier in advance and built the gate a first release must pass.

- **The tiers.** Each of the 18 CCSD rows has a release decision. Rows 1, 2, 3, 7, and 16 may be released once de-identified, each with a technique for its imagery, text, and geospatial detail, its parameters, and a utility floor. The other 13 are never released as datasets, each with its reason. A row holding people uses the dev/test techniques the privacy officer already approved, rather than a second set.
- **The gate.** `release.py gate` refuses a release unless six conditions hold: each row is releasable, the techniques applied are exactly its row's, the basis for disclosure is recorded, a re-identification test is filed, provenance verified at the partner-release point, and both approvers signed before release.
- **Text de-identification.** `release.py text` runs Presidio with the program's own recognizer for the ten-digit DoD ID number added to Presidio's predefined ones.
- **The plan.** DMP Section 4's release table is generated from the tiers.

A trial on a notional sample found that Presidio scores a phone number without context words at 0.4, under the 0.5 threshold, so it passed unmasked. Phone numbers are now taken from 0.3, and the rerun masked it.

## Artifacts

| Artifact | Kind |
|---|---|
| [The release tiers](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/release.yaml), [the gate and its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/release.py), and [their test](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/test_release.py) | Real, in this repository |
| [The DoD ID number recognizer](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/presidio/recognizers.yaml) | Real, in this repository |
| [The Presidio trial input](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/fixtures/release-text-sample.txt) and [its output](presidio-trial.txt) | Real, in this repository |
| [DMP, Section 4](https://github.com/jessestarkey/Kestrel/wiki/Data-Management-Plan), generated in part by [plans.py](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/plans.py) | Real, in this repository |

## How It Was Verified

- The release test rejects ten broken tier sets and refuses seven broken releases, among them a row that is never released, a missing technique, unverified provenance, and an approval dated after release.
- Presidio 2.2.366 with spaCy's `en_core_web_lg` 3.8.0 ran in `python:3.12-slim` against the sample. It replaced the person, email address, phone number, and DoD ID number, and left the vehicle and equipment annotations intact. The operator and recognizer syntax was checked against Presidio's documentation.
- A first real release is confirmed on a live system, with its motivated-intruder test, under Motivated-Intruder Re-Identification Testing.
