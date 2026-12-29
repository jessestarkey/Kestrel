# DA-1.9.3: Data Minimization Requirement Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-05-12, on the demo clock |
| Story | [DA-1.9](https://github.com/jessestarkey/Kestrel/issues/998) |
| Issue | [#1001](https://github.com/jessestarkey/Kestrel/issues/1001) |
| Performed by | Data Team lead, with the privacy officer |
| Approved by | Configuration Control Board, [CCB-2027-104](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-12(1) (partial), SI-12(2) (partial), SA-8(33) (full), PM-25 (partial) |
| Revised | 2030-08-31, by Kendra Voss, ISSO. PM-25 (partial) was added to Controls supported under CCB-2027-217, since SABER 2.0 claims it at this activity. The minimization rules the privacy officer approved cover personal information in test, training, and research data, and the component privacy program sets the policy. The work and its date above are unchanged |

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
