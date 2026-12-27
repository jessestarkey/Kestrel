# GV-5.7.1: ATO Package Submission

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [GV-5.7](https://github.com/jessestarkey/Kestrel/issues/1472) |
| Issue | [#1473](https://github.com/jessestarkey/Kestrel/issues/1473) |
| Performed by | Security Team (ISSM) |
| Approved by | Configuration Control Board, [CCB-2027-167](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PM-10 (partial) |

## What Was Done

The government AO's staff stated fourteen requirements the ATO package must meet, recorded as a notional delivery. A package plan now maps each of 16 artifacts to the requirements it answers, the outcome that produces it, and the date it must be ready. The SAR is ready when the assessment is due on 2029-05-31, the RAR by 2029-06-09, and the attestation by 2029-06-15. The submission is planned for 2029-06-16, 14 days before the decision on 2029-06-30.

Before submission, the ISSM records each artifact as packaged with the digest of each source file. A check then fails any artifact whose source changed afterwards, so the package never carries a superseded version. Nothing is packaged yet, since the ATO assessment runs until 2029-05-31. A new Authorization to Operate page sets the procedure and carries the plan's tables.

## Artifacts

| Artifact | Kind |
|---|---|
| [The package plan](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/package.yaml) | Real, in this repository |
| [The check and page writer](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/package.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/test_package.py) | Real, in this repository |
| [The Authorization to Operate page](https://github.com/jessestarkey/Kestrel/wiki/Authorization-to-Operate), Section 1 | Real, in this repository |
| [The AO's package requirements](delivery-ao-package-requirements.md) | Notional delivery |
| The package as submitted through eMASS | Notional, after the assessment ends |

## How It Was Verified

The check passes on the committed plan. Its test packages an artifact in a temporary directory, confirms it passes unchanged, and rejects it once its source changes. A line ending change alone does not supersede it. The test also rejects an unanswered requirement, a source that does not exist, and an artifact ready before its producing outcome is done. It also rejects a submission too close to the decision, and a submitted package with an artifact not packaged.
