# CO-3.1.3: Audit Findings Tracking and Remediation Verification

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2030-05-31, on the demo clock |
| Story | [CO-3.1](https://github.com/jessestarkey/Kestrel/issues/1593) |
| Issue | [#1596](https://github.com/jessestarkey/Kestrel/issues/1596) |
| Performed by | Marcus Oyelaran, ISSM, with Dana Whitfield, program manager |
| Approved by | Configuration Control Board, [CCB-2027-203](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

The program manager sent the High finding, IA-2030-01-01, to the government AO on 2030-05-02, ahead of the report's date of 2030-05-05. The management responses went on 2030-05-14, ahead of 2030-05-15, answering each point the report asks a response to state.

Each finding has a Jira record, AUD-101 to AUD-105 (Notional), for the office's verification. The ISSM also opened POAM-2030-018 to POAM-2030-022 on 2030-05-14, since no fix can be verified by its due date.

## Artifacts

| Artifact | Kind |
|---|---|
| [The High finding sent to the AO](ia-2030-01-01-to-ao.md) | Real, in this repository |
| [The management responses](management-responses-ia-2030-01.md) | Real, in this repository |
| The Jira records AUD-101 to AUD-105 | Notional |
| [The assessment and audit register](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/audits.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/check_audits.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/test_check_audits.py) | Real, in this repository |

## How It Was Verified

`python tools/compliance/check_audits.py` holds the register to the filed deliveries, the POA&M, the pentest register, and the Compliance Program Plan. `python tools/compliance/test_check_audits.py` shows it rejects a broken copy. The check fails a High finding not sent by its date, responses sent late, findings that differ from the report, or a finding past its due date with no POA&M item.
