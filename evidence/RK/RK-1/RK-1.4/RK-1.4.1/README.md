# RK-1.4.1: Risk Acceptance Request and Approval Workflow

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-27, on the demo clock |
| Story | [RK-1.4](https://github.com/jessestarkey/Kestrel/issues/1518) |
| Issue | [#1519](https://github.com/jessestarkey/Kestrel/issues/1519) |
| Performed by | PMO ISSE Jordan Ellery, with ISSM Marcus Oyelaran |
| Approved by | Configuration Control Board, [CCB-2027-099](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-7 (partial) |

## What Was Done

The Risk Acceptance Process sets the route from a request to a decision. The team that owns the affected asset requests an acceptance in Jira Service Management, naming the source finding, the risk, the affected CCSD rows, the compensating measures, and a duration of a year or less. The ISSM scores the residual risk under Section 1 of the Risk Management Program Charter. The rating and the CCSD rows then select the deciding role from the acceptance ladder in the risk appetite statement. A request touching CCSD rows 6, 8, 10, or 13 always falls in the flight safety and keys column.

The process routes in three ways. First, a Very Low risk, or a Low risk outside those rows, goes to the PMO ISSE under the AO's delegation. Second, any other risk the ladder carries goes to the AO. Third, a risk in a never-carried band is refused at intake. The deciding authority is never the team whose delivery the finding blocks. A request with no compensating measure is returned, and one that cannot state a duration goes to Policy Exception Authority or the AO.

The process was used at once on the three findings holding the Confluence threat model's design gate. The PMO ISSE accepted the two scored Low. These are the shared home's NFS share authenticating no client (ACC-2028-001) and the session cookie not bound to its device (ACC-2028-002). The DMZ gateway's missing containment disposition scored Moderate (2 x 4), since quarantining the gateway would stop every application behind it, so the AO accepted it (ACC-2028-003). With nothing left open, the PMO ISSE cleared the gate.

A hardening waiver uses the same route. Its record cites the acceptance by register ID, and its own check reads the acceptance through `acceptances.py`, whose `in_force` function returns it only while it is granted and unexpired.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Risk Acceptance Process](https://github.com/jessestarkey/Kestrel/wiki/Risk-Acceptance-Process), version 1.0, Section 1 | Real, in this repository |
| [The risk acceptance register](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/acceptances.yaml), standing in for eMASS, and [its reader for other checks](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/acceptances.py) | Real, in this repository |
| [The acceptance check](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/check_acceptances.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/test_check_acceptances.py) | Real, in this repository |
| [The Confluence threat model's tracking](https://github.com/jessestarkey/Kestrel/blob/main/threat-models/models/modular-apps-repo/confluence/08-risk-tracking.yml) and [the cleared gate](https://github.com/jessestarkey/Kestrel/blob/main/threat-models/register.yaml) | Real, in this repository |
| The three Jira Service Management requests, RACC-1 to RACC-3, and the AO's decision on ACC-2028-003 in eMASS | Notional |

## How It Was Verified

- The acceptance check passes on the register. It recomputes each rating from Section 1's bands and each deciding role from the ladder, and fails a delegated acceptance above the PMO ISSE's ceiling.
- Its test rejects twenty broken registers. Among them are a rating that does not match its score, a flight safety row in a delegated acceptance, a never-carried risk accepted, and an authority accepting what blocks its own team.
- The threat model gate check passes with the gate cleared and no finding open. Its test now also rejects a gate cleared with one acceptance withdrawn, and a gate returned with nothing open.
- Azure Files NFS shares support no user or client authentication and rely on network rules, as Microsoft's NFS protocol documentation for Azure Files states. That documentation also confirms encryption in transit through the AZNFS mount helper, which ACC-2028-001 relies on.
