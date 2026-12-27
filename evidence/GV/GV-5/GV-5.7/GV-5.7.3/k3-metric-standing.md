# GV-5.7.3 Condition K3: The Standing of Each Version 2.0 Metric

> **Notional system.** KESTREL is fictional. This record shows how a program reports which continuous monitoring metrics produce live results, and when each of the rest will report.

| Field | Value |
|---|---|
| Condition | K3 of [the AO's decision on the full Continuous Monitoring Plan](decision-c12-conmon-plan.md), due 2030-07-31 |
| Plan | Version 2.0, in force from 2030-07-01, on the plan page |
| Read | 2030-07-24, on the demo clock |
| Read by | Marcus Oyelaran, ISSM, with Jordan Ellery, PMO ISSE |
| Sent | 2030-07-31, as item 7 of [the addendum](c11-package-addendum.md) |
| Result | 31 metrics live, 1 live in part, and 9 with no live result yet |

## How Each Metric Was Read

Version 2.0 holds 41 metrics, the 36 of version 1.4 and five added by CMR-2028-03, CMR-2028-04, CMR-2028-05, CMR-2029-01, and CMR-2030-05. For each one, the ISSM and the PMO ISSE read its producing tool's results as filed in the repository. A metric counts as live only if its tool has filed a dated result that is not marked Notional.

The AO named two metrics that rest on Notional results. Both are listed below with no live result, tied to POAM-2030-023 as K3 directs.

## The Standing

| No. | Focus Area | Metric | Producing Outcome | Standing |
|---|---|---|---|---|
| 1 | Identity | Accounts dormant 35 days and still enabled | ID-1.8 | Live. The producing tool files dated results |
| 2 | Identity | Access reviews completed on time | ID-1.9 | Live. The producing tool files dated results |
| 3 | Identity | Standing privileged role assignments outside break-glass | ID-4.3 | Live. The producing tool files dated results |
| 4 | Identity | Break-glass account use | ID-4.6 | Live. The producing tool files dated results |
| 5 | Identity | AI agent tool approvals past their expiry | ID-3.3 | No live result. Phase 3, since no agent is in operational use. Reports from the first agent cleared to field, by 2030-11-27 under POAM-2030-014 to POAM-2030-016 |
| 6 | Identity | Unused grants still in place 14 days after their proposal, CMR-2028-05 | Version 2.0 | Live. The producing tool files dated results |
| 7 | Device and Infrastructure | Critical and high vulnerabilities past their VPMP deadline | DI-4.8 | No live result. The ACAS results are Notional. Reports from the credentialed results POAM-2030-023 files by 2030-07-31 |
| 8 | Device and Infrastructure | Unapproved configuration drift on Tier 0 or DMZ assets | DI-4.4 | Live. The producing tool files dated results |
| 9 | Device and Infrastructure | Agentable hosts without a reporting EDR sensor | DI-5.4 | Live. The producing tool files dated results |
| 10 | Device and Infrastructure | Assets without a resolving owner | DI-1.3 | Live. The producing tool files dated results |
| 11 | Device and Infrastructure | Fleet configuration drift from the manufacturer baseline | DI-4.7 | No live result. Phase 3 at the fleet. Reports from the first fleet maintenance window after the live confirmations of POAM-2030-006, by 2030-12-18 |
| 12 | Network and Environment | Firewall running policy differing from its repository | NE-1.1 | Live. The producing tool files dated results |
| 13 | Network and Environment | Public access re-enabled on a managed service | NE-2.1 | Live. The producing tool files dated results |
| 14 | Network and Environment | Reachable services missing from the PPSM baseline | NE-2.12 | Live. The producing tool files dated results |
| 15 | Network and Environment | Rogue access points or unauthorized radios | NE-1.8 | Live. The producing tool files dated results |
| 16 | Network and Environment | Sessions outside the conduit model, CMR-2028-04 | Version 2.0 | Live at the IT/OT DMZ. No live result at the sites, which start in Phase 3 with POAM-2030-006, by 2030-12-18 |
| 17 | Application | Pipeline gate overrides | AP-4.5 | Live. The producing tool files dated results |
| 18 | Application | Fielded dependencies with critical vulnerabilities past deadline | AP-5.12 | Live. The producing tool files dated results |
| 19 | Application | Unsigned images admitted to a cluster | AP-2.13 | Live. The producing tool files dated results |
| 20 | AI | Model drift past its certified threshold | AI-9.1 | No live result. Phase 3, since no AI use case is in operational use. Reports from the first Certification to Field record, by 2030-10-31 under POAM-2030-013 |
| 21 | AI | Canary prompt failures | AI-9.5 | No live result. Phase 3, on the same date as model drift |
| 22 | AI | Agent actions outside approved scope | AI-8.7 | No live result. Phase 3, on the same date as the agent tool approvals |
| 23 | AI | Production models with no drift check inside their window, CMR-2029-01 | Version 2.0 | No live result. Phase 3, on the same date as model drift |
| 24 | Data | Certificates within 30 days of expiry without a renewal | DA-3.9 | Live. The producing tool files dated results |
| 25 | Data | Key operations by an identity outside its role | DA-3.6 | Live. The producing tool files dated results |
| 26 | Detection | Tier 1 log sources silent | DE-3.1 | Live. The producing tool files dated results |
| 27 | Detection | Telemetry feed to the CSSP stalled | RS-1.7 | Live. The producing tool files dated results |
| 28 | Detection | Time drift between the cloud and the data center | DE-3.4 | Live. The producing tool files dated results |
| 29 | Response | Incidents acknowledged within the IRP deadlines | RS-2.5 | Live. The producing tool files dated results |
| 30 | Recovery | Tier 1 backup jobs missed or failed | RC-1.6 | Live. The producing tool files dated results |
| 31 | Recovery | Restore tests failed | RC-3.2 | Live. The producing tool files dated results |
| 32 | Recovery | Restore results outside their objective with no disposition after 30 days, CMR-2028-03 | Version 2.0 | Live. It reads `infra/backup/objective-validation.yaml` |
| 33 | Recovery | Tier 1 systems with no matching job or no restore test in its window, CMR-2030-05 | Version 2.0 | No live result. In force from 2030-07-01, with its first result due 2030-08-31 from the backup coverage baseline |
| 34 | Governance | Expired exceptions still in effect | GV-2.2 | Live. The producing tool files dated results |
| 35 | Governance | Accounts with lapsed training or rules of behavior still enabled | GV-2.3 | Live. The producing tool files dated results |
| 36 | Governance | CCSD tailoring action 3 date | GV-5.10 | Live. The producing tool files dated results |
| 37 | Governance | CCSD tailoring action 6 annual review | GV-5.10 | Live. The producing tool files dated results |
| 38 | Risk | POA&M milestones overdue | RK-1.8 | Live. The producing tool files dated results |
| 39 | Risk | Risk acceptances within 30 days of expiry | RK-1.4 | Live. The producing tool files dated results |
| 40 | Compliance | Hosts not scanned in their scan window | CO-1.2 | No live result. The scan results are Notional. Reports from the credentialed results POAM-2030-023 files by 2030-07-31 |
| 41 | Compliance | Evidence gaps for controls in the next assessment cycle | CO-1.3 | Live. The producing tool files dated results |

The rows count 31 live, 1 live in part, and 9 with no live result, which make 41.

## The Metrics With No Live Result

Two metrics wait on POAM-2030-023, whose credentialed results are due 2030-07-31. If that item slips, both metrics slip with it, and the slip goes to the AO under the item's own owner. Six wait on Phase 3, which starts only as each AI use case, agent, or fleet component clears its gate. CMR-2028-04 also waits on Phase 3 at the sites. Each date above is the latest completion of the item it rests on. CMR-2030-05 is new from 2030-07-01, and its first monthly result falls due on 2030-08-31.

## Limits

This record states each metric's standing on 2030-07-24. It does not state that a live metric is effective. That judgment belongs to the SCA's assessment and the first six-monthly trend analysis, due 2030-12-31.
