# AP-3.4.4: Business Logic and Abuse Case Testing

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-3.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Mission Team 1 and Mission Team 2, on Platform Team tooling (Priya Raman, ISSO) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-11(2) (partial) |

## What Was Done

Three abuse sequences turn threat model abuse cases into tests. The operator approval sequence traces to TM-009, the partner release sequence to the ASP, and the cross-team sequence to TM-008.

Together they skip, reorder, replay, and race steps, and change values the workflow assumes only it sets. The cross-team sequence runs now. The approval and partner release sequences wait on PLAT-1342 and PLAT-1243, which build their test hooks.

## Artifacts

| Artifact | Kind |
|---|---|
| [The API test register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/api-tests.yaml) | Real, in this repository |
| [The threat model register](https://github.com/jessestarkey/Kestrel/blob/main/threat-models/register.yaml) | Real, in this repository |
| [The testing check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_app_testing.py) | Real, in this repository |
| PLAT-1342 and PLAT-1243 | Notional |

## How It Was Verified

- The testing check confirms every sequence traces to an abuse case in its application's threat model or to the design, and that all five step classes and the three named workflows are covered.
- Its test rejects an invented abuse case, a sequence on an undeclared route, and a missing workflow.
- The script test confirms two concurrent approvals of one draft fail.
