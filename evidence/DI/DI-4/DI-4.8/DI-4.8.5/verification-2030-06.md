# DI-4.8.5 June 2030 Verification: FP-2029-001 on Each Station, and the Window Record Dates

> **Notional system.** KESTREL is fictional. This record shows what an ISSO's verification of a fleet fix against the station logs holds. The log entries and station counts below are notional.

| Field | Value |
|---|---|
| Answers | POAM-2030-007, milestone 2030-06-28, from SAR-2030-006 and ASR-2030-01-F14 |
| Performed | 2030-06-11, on the demo clock |
| Performed by | Tomás Herrera, ISSO, who took no part in the window work or the withdrawn closure |
| Reported to | Marcus Oyelaran, ISSM |
| Procedure | [VPMP Section 4](https://github.com/jessestarkey/Kestrel/wiki/Vulnerability-and-Patch-Management-Plan#4-otics-vendor-validated-remediation) |

## What Was Verified

The ISSO verified FP-2029-001 on every ground control station against the station logs, not against the window records. Fleet Operations exported each station's software installation log and boot log under the June window's change record. The ISSO read them on the Security Team's review host.

| Station | 7.4.2 installed | Source |
|---|---|---|
| Each fleet station at operating site 1 | 2029-06-05, inside the window | The station's installation log |
| Each fleet station at operating site 2 | 2029-06-05, inside the window | The station's installation log |
| spare-gcs-01, the bench spare | 2029-02-16, at its trial | The spare's installation log |

Every station's boot log shows 7.4.2 at each boot since its load, through the window of 2030-06-04. No station's boot log shows software 7.4.1 after the window of 2029-06-05.

## The Window Record Dates

ASR-2030-01-F14 found that both window records gave 2030-01-21 as their recorded date, while each answers SAR-2030-006, delivered on 2030-02-13. The ISSO traced the cause of that conflict to the log export. The date 2030-01-21 is when Fleet Operations exported the station logs, and both records were written on 2030-02-20, when milestone 1 closed.

Each record now carries a Written row with 2030-02-20, beside its Recorded row, which is kept as filed. The window record of 2030-06-04 carries both dates from the start.

## Result

FP-2029-001 is loaded on every station, and the register's spare and window entries match the logs. Milestone 2 of POAM-2030-007 is met, and the item closes on this verification.
