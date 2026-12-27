# CO-3.2.3: External Audit Findings Tracking and Closure

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2030-05-31, on the demo clock |
| Story | [CO-3.2](https://github.com/jessestarkey/Kestrel/issues/1598) |
| Issue | [#1601](https://github.com/jessestarkey/Kestrel/issues/1601) |
| Performed by | Marcus Oyelaran, ISSM, with Dana Whitfield, program manager |
| Approved by | Configuration Control Board, [CCB-2027-203](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

The inspection results came on 2030-05-24, overall Marginal, with F01 closed by the team. The program manager answered on 2030-05-30, ahead of the dispute date of 2030-06-14, accepting every open finding.

F02, F03, and F05 take POAM-2030-023 to POAM-2030-025, and F04 reopens POAM-2030-008. CMP Section 3 no longer names PostgreSQL 15 as the database Ansible Automation Platform runs.

## Artifacts

| Artifact | Kind |
|---|---|
| [The inspection results](delivery-results-cri-2030-014.md), with [their data](delivery-results-cri-2030-014.yaml) | Notional, delivered by the team and filed unchanged |
| [The program's response](response-cri-2030-014.md) | Real, in this repository |
| [The POA&M](https://github.com/jessestarkey/Kestrel/blob/main/tools/poam/poam.yaml) | Real, in this repository |
| [The assessment and audit register](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/audits.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/check_audits.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/test_check_audits.py) | Real, in this repository |

## How It Was Verified

`python tools/compliance/check_audits.py` holds the register to the filed deliveries, the POA&M, the pentest register, and the Compliance Program Plan. `python tools/compliance/test_check_audits.py` shows it rejects a broken copy. The check fails a finding with no disposition, a closed route the team's own results do not show, or a response sent after the dispute date.
