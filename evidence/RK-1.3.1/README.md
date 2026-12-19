# RK-1.3.1: Risk Register Structure and Intake Process

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RK-1.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (ISSM) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-3 (partial) |

## What Was Done

The ISSM defined the register's schema and opened twelve named intake routes.

- **The schema.** Each entry carries the risk, its source record, the SCTM controls, the CCSD rows, the likelihood, impact, and rating under the charter's Section 1, and a treatment. It also carries a named owner, a review date, a status, and the owner's updates. The treatment is one of mitigate, accept, avoid, or transfer, and the states are open, treating, accepted, escalated, and closed.
- **The routes.** Threat models, architecture risks, STIG Risk Tracking, penetration tests, and the SAR each have a route. So do continuous monitoring, AI certification, supply chain and emerging technology assessments, the threat brief, the POA&M, and risk acceptances. Each route names the SIP outcomes that feed it.
- **Deduplication.** Two open entries may not share a source record, so a repeat updates the existing entry at intake.
- **The first entries.** Eight entries came from the four open POA&M items and the four granted acceptances, each linked by record ID.

## Artifacts

| Artifact | Kind |
|---|---|
| [The risk register](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/register.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/check_register.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/test_check_register.py) | Real, in this repository |
| [The Risk Register procedure](https://github.com/jessestarkey/Kestrel/wiki/Risk-Register), with tables written by [register_report.py](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/register_report.py) | Real, in this repository |
| The register's Jira project | Notional, would exist in a live system |

## How It Was Verified

- The check confirms every route names outcomes in the SIP and that the routes cover every source the design names. Each entry's score matches its rating band, and an accepted risk carries its acceptance's score.
- Its test rejects twenty-three broken copies, among them a duplicate source record, a rating that does not match the score, and a mitigated risk with no POA&M item.
