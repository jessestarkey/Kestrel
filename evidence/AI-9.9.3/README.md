# AI-9.9.3: Operational Threshold Breach Re-Assessment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-9.9](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (PMO ISSE), with the ML Team and mission teams |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CA-7 (partial) |

## What Was Done

A re-test result below its minimum now opens a re-assessment under the [re-testing register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/retesting.yaml). The ISSM decides with the owning team whether the target continues under compensating controls meanwhile, before the root cause is known. At AL 4 the target is suspended, at AL 3 it continues for up to 30 days under closer watch, and at AL 1 and AL 2 it continues.

The government AO is notified at AL 3 and AL 4. The breach is disposed of by remediation, compensating controls, or an acceptance whose ai_gate block names the operational re-test, and the failure reopens certification. A breach that meets Ongoing Authorization's reauthorization criteria also goes to Security Impact Analysis. The register holds the record template, and no re-assessment has been opened.

## Artifacts

| Artifact | Kind |
|---|---|
| [The breach rules and record template](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/retesting.yaml) | Real, in this repository |
| [The re-assessment function](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/retest.py) | Real, in this repository |
| [AISP Section 3](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#3-robustness-requirements-and-cyber-te-methodology), use during re-assessment | Real, in this repository |
| Each re-assessment record | Notional, after the first breach |

## How It Was Verified

- The tool test suspends an AL 4 target and notifies the AO, and lets an AL 1 target continue without notice.
- The check holds the continued-use rules to AISP Section 3's table, and rejects an AL 4 breach with no AO notice and an acceptance that is not an operational re-test acceptance.
