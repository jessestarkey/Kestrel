# DA-1.9.3: Data Minimization Requirement Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DA-1.9](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Data Team lead, with the privacy officer |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-12(1) (partial), SI-12(2) (partial), SA-8(33) (full) |

## What Was Done

Five rules state what KESTREL may collect and keep for each purpose: intelligence collection, model training and research, sign-in, service desk support, and security monitoring. Each rule names its CCSD rows and its approver.

Every information type holding personal information falls under a rule the privacy officer approved. The training rule keeps imagery of people out of training sets unless the AISP allows it, and then blurred or cropped.

## Artifacts

| Artifact | Kind |
|---|---|
| [The DMP](https://github.com/jessestarkey/Kestrel/wiki/Data-Management-Plan), Section 5, Minimization | Real, in this repository |
| [The DMP file](https://github.com/jessestarkey/Kestrel/blob/main/tools/dmp/dmp.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/dmp/check.py) | Real, in this repository |

## How It Was Verified

- The check fails on a type holding personal information with no rule the privacy officer approved, and when no rule covers training data. Its test proves each.
