# RS-1.2.4: Response Capability Resourcing and Management Support

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-12-13, on the demo clock |
| Story | [RS-1.2](https://github.com/jessestarkey/Kestrel/issues/1205) |
| Issue | [#1209](https://github.com/jessestarkey/Kestrel/issues/1209) |
| Performed by | Security Team (ISSM) |
| Approved by | Configuration Control Board, [CCB-2027-155](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

The register now states what the response capability needs and what the program manager commits to. Staffing is three ISSOs and four security analysts, so each analyst stands the primary rotation one week in four and three ISSOs share the backup.

The tooling lines are the CSSP agreement and its containment amendment, Splunk Enterprise Security and SOAR, Jira Service Management, and the paging service. Each names its contract in the Security Implementation Plan and its funding line.

The program manager, Dana Whitfield, endorses the staffing and tooling as a standing commitment reviewed with the IRP each year, not a one-time budget line. A departure below the staffing numbers is a revision trigger for the IRP.

Items to confirm on a live system:
- That the program budget carries each tooling line for FY29.

## Artifacts

| Artifact | Kind |
|---|---|
| [The response team register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/team.yaml), resourcing section | Real, in this repository |
| [IRP Section 1](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#1-team-structure-authorities-and-resourcing) | Real, in this repository |
| The program manager's endorsement, signed 2028-12-12 | Notional, would exist in a live system |

## How It Was Verified

- The team check confirms the staffing matches the responders and IRP Section 1, every tooling line names a contract the SIP lists, and the endorsement is standing and reviewed each year.
- Its test rejects staffing that differs from the register, an unknown contract, and an endorsement granted once.
