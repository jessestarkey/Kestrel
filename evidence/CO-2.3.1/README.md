# CO-2.3.1: Annual Review Scope and Methodology Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2030-05-31, on the demo clock |
| Story | [CO-2.3](https://github.com/jessestarkey/Kestrel/issues/1588) |
| Issue | [#1589](https://github.com/jessestarkey/Kestrel/issues/1589) |
| Performed by | SCA, with Marcus Oyelaran, ISSM, and Jordan Ellery, PMO ISSE, for the program-side approvals |
| Approved by | Configuration Control Board, [CCB-2027-203](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CA-2(2), CA-7(5) |

## What Was Done

The SCA's lead assessor sent the scope and methodology for ASR-2030-01 on 2030-03-02, and it is filed unchanged. It sets 55 controls, the methods for each, a penetration test by the SCA's subcontractor Tern Point, and fieldwork from 2030-04-01 to 2030-05-15.

The program gave the three approvals the scope asked of it. The ISSM concurred on scope, evidence, and access on 2030-03-13. The PMO ISSE confirmed the control list against SCTM 0.101 the same day, correcting nothing. The ISSM approved rules of engagement ROE-ASR-2030-01 on 2030-03-27, and Tern Point signed them, so all three came before fieldwork opened.

## Artifacts

| Artifact | Kind |
|---|---|
| [The scope and methodology](delivery-scope-and-methodology.md), with [its data](delivery-scope-and-methodology.yaml) | Notional, delivered by the SCA and filed unchanged |
| [The program's approvals of the scope](approval-asr-2030-01.md) | Real, in this repository |
| [The pentest register](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/pentest.yaml), engagement PT-ASR-2030-01 with its rules of engagement | Real, in this repository |
| [The assessment and audit register](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/audits.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/check_audits.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/test_check_audits.py) | Real, in this repository |

## How It Was Verified

`python tools/compliance/check_audits.py` holds the register to the filed deliveries, the POA&M, the pentest register, and the Compliance Program Plan. `python tools/compliance/test_check_audits.py` shows it rejects a broken copy. The check fails an approval given after its requested date or after fieldwork opened, or by someone other than the person the scope names. It also fails rules of engagement the pentest register does not record as approved by the ISSM in office.
