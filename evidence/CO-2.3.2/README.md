# CO-2.3.2: Annual Review Execution and Findings Documentation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2030-05-31, on the demo clock |
| Story | [CO-2.3](https://github.com/jessestarkey/Kestrel/issues/1588) |
| Issue | [#1590](https://github.com/jessestarkey/Kestrel/issues/1590) |
| Performed by | SCA, with Marcus Oyelaran, ISSM, for access and evidence |
| Approved by | Configuration Control Board, [CCB-2027-203](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CA-2, CA-2(2), CA-7(5) |

## What Was Done

The ISSM furnished the evidence on 2030-03-27 through read-only assessor accounts, and sent the CSSP notice on 2030-04-08. Fieldwork ran from 2030-04-01 to 2030-05-15, and Tern Point tested from 2030-04-13 to 2030-04-30 and sent its summary to the lead assessor on 2030-05-07.

The report came on 2030-05-29 with the test summary, and Revision 1 replaced it on 2030-05-31. It determined 55 controls, 34 Satisfied and 21 Other Than Satisfied, with fifteen findings: one High, seven Medium, and seven Low. The report and the test summary are both filed unchanged in this folder.

The pentest register records the test as engagement PT-ASR-2030-01 and its two findings, TPF-2030-001 and TPF-2030-002, against the tester's ratings, and TPF-2030-001 enters the risk register as RISK-2030-013.

## Artifacts

| Artifact | Kind |
|---|---|
| [The annual review report, Revision 1](delivery-annual-review-report.md), with [its data](delivery-annual-review-report.yaml) | Notional, delivered by the SCA and filed unchanged |
| [Tern Point's test summary](delivery-tern-point-pentest-summary.md), with [its data](delivery-tern-point-pentest-summary.yaml) | Notional, delivered through the SCA and filed unchanged |
| [The evidence furnished to the SCA](evidence-furnished-asr-2030-01.md) | Real, in this repository |
| [The pentest register](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/pentest.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/check.py) | Real, in this repository |
| [The assessment and audit register](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/audits.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/check_audits.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/test_check_audits.py) | Real, in this repository |

## How It Was Verified

`python tools/compliance/check_audits.py` holds the register to the filed deliveries, the POA&M, the pentest register, and the Compliance Program Plan. `python tools/compliance/test_check_audits.py` shows it rejects a broken copy. The check fails a delivery whose digest has changed, a cited path that neither exists nor has an answer, or evidence furnished after the scope's date. `python tools/pentest/check.py` holds the two findings to the VPMP model and the risk register.
