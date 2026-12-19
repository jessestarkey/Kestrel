# AI-1.2.2: Differential Privacy/Anonymization Requirement Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-1.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (privacy officer) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-19 (partial), SI-19(4) (partial), SI-19(6) (partial) |

## What Was Done

Each data category in the privacy requirements now states its de-identification technique, its parameters, and the utility floor the technique must meet. The Data Team and the ML Team set each floor with the privacy officer, since they must meet it.

- **Dev/test imagery.** People the person-detection model finds at 0.30 confidence or above are blurred or cropped. The cloud detection model's mean average precision on the blurred test set must stay within 2 points of the unblurred set.
- **Free text in training records.** Presidio replaces names, email addresses, phone numbers, Social Security numbers, and DoD ID numbers with their entity type. Labels, timestamps, and object classes are kept.
- **Data kept without a technique.** Raw collection for training, security telemetry, and the coding agent's notes keep their personal information, each under a requirement that limits it, PR-2, PR-9, and PR-10.
- **Differential privacy.** KESTREL uses none, since its models do not learn about individuals. The check requires epsilon and delta if a category ever elects it.

The AISP's technique table is generated from the file, so the plan and the requirements cannot differ.

## Artifacts

| Artifact | Kind |
|---|---|
| [The privacy requirements](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/requirements.yaml), [their check](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/check_requirements.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/test_check_requirements.py) | Real, in this repository |
| [AISP, Section 1](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan), generated in part by [plans.py](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/plans.py) | Real, in this repository |

## How It Was Verified

- The check fails when a technique is not one the AISP allows, when a technique lacks its parameters, utility floor, or the team it was set with, and when personal data is kept with no technique and no requirement citing it.
- `plans.py --check` confirms the AISP's table matches the file.
- The parameters themselves are confirmed against the first training set under Training Data Privacy Controls.
