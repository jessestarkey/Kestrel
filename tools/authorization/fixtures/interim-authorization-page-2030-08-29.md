> **Notional system.** KESTREL is fictional. This page stands in for the AO's decision in eMASS. The [authorization record](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/iatt.yaml) holds its terms, and a check in the Validate infrastructure workflow holds the record to them.

# KESTREL Interim Authorization to Test

| Field | Value |
|---|---|
| Decision | Interim authorization to test |
| Authorizing official | The government AO |
| Requested | 2028-02-03, by Marcus Oyelaran, ISSM |
| Granted | 2028-02-04 |
| Ends | 2030-08-31, or at the ATO decision if it comes first, or sooner if the AO gives notice that a condition has lapsed. The end as granted was 2029-06-30, and IATT-2028-EXT set 2030-05-31 |
| Extension | IATT-2028-EXT, requested 2029-06-18 by Marcus Oyelaran, ISSM, to 2030-06-30. Granted by the government AO on 2030-01-08 to 2030-05-31, with the scope unchanged and new conditions. [The decision](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.4/decision-iatt-2028-ext.md) |
| Further extension | IATT-2028-EXT2, requested 2030-04-15 by Marcus Oyelaran, ISSM, to 2030-08-31. Granted in full by the government AO on 2030-05-06, with F29 and F30 added and new conditions. The AO expects it to be the last extension. [The decision](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.4/decision-iatt-2028-ext2.md) |
| ATO decision | Deferred by the government AO on 2030-05-31 on package PKG-2030-01, with no ATO granted or denied. The addendum is due 2030-07-31, and the AO decides by 2030-08-30. [The decision](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.2/decision-ato-pkg-2030-01.md) |
| Ends on notice | A second breach of a reporting condition, or a second inaccurate report to the AO, ends the authorization on the AO's notice |
| Lapse | 2029-07-01 to 2030-01-07, ratified by the AO in IATT-2028-EXT as testing within the original scope and conditions |
| Basis | CCSD 1.1, SADD 1.0, SSP 0.91, SCTM 0.81, the interim Continuous Monitoring Plan, the interim Incident Response Plan, and the POA&M |
| Recorded by the board | [CCB-2027-089](Configuration-Control-Board-Decision-Log) |

---

## Scope

KESTREL may build its cloud, data center, and pipeline, and run integration tests with spare aircraft and the simulator. The test never touches a fielded aircraft, flies a live mission, or releases a product to a partner or the IL6 enclave.

The flows that reach an aircraft or a ground control station, F1, F2, F3, F6, and F34, run only with the spare aircraft and the simulator.

## Connections

| Flow | Purpose |
|---|---|
| F11 | Security telemetry and incident reports to the CSSP |
| F31 | Threat indicators and directives from the CSSP |
| F14 | Performer source code pushes and pulls through the access point |
| F15 | Performer remote desktop sessions through the access point |
| F38 | Program Office approvals through the access point |
| F40 | Service desk tickets and access requests through the access point |
| F44 | Documentation platform sessions through the access point |
| F28 | Government-furnished prior collection admitted for training |
| F29 | Outbound allow-listed classes the SADD names, including the Microsoft 365 DoD tenant, PKI revocation, the time reference, the threat feed, and the paging service. Added by IATT-2028-EXT2 on 2030-05-06, with its use since 2028 ratified |
| F30 | Outbound allow-listed classes the SADD names, including package sources through the mirror. Added by IATT-2028-EXT2 on 2030-05-06, with its use since 2028 ratified |

| Excluded flow | Why |
|---|---|
| F7 | No analyst or partner sessions before the ATO |
| F13 | Nothing is received from the IL6 enclave before the ATO |
| F17 | The CSSP's VDI access waits for its host pool to be built. Its own subnet, under condition C1, is in place |

## Data

The test uses the government-furnished prior collection the AO admits over F28, recorded with its provenance, and synthetic data built for testing. No operational mission data enters before the ATO.

## Delegation

The AO added a standing delegation of risk acceptance to this decision on 2028-03-01, on approving the risk appetite statement. The PMO ISSE may accept residual risk on the AO's behalf, up to Very Low for CCSD rows 6, 8, 10, and 13 and up to Low elsewhere. The [Risk Management Program Charter](Risk-Management-Program-Charter), Section 2, sets how it is used, and the ATO decision carries it forward.

## Conditions

| ID | Condition | Owner | Due | POA&M item | Status |
|---|---|---|---|---|---|
| C1 | Give the CSSP's VDI pool its own subnet and firewall rule before its analysts get interactive access | Platform Team | 2028-06-30 | POAM-2028-001 | Closed on 2028-06-30 |
| C2 | Put each root's state copy in US Gov Arizona and record a spoke rebuild there. File how the 2029 closure was verified, by 2030-06-14 | Platform Team | 2030-07-31, reopened by ATO-2029. First due 2028-12-31, then 2029-02-28 | POAM-2028-002 | Open, awaiting the AO since 2030-07-31, on [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/c11-package-addendum.md) |
| C3 | Name a validated module for every use in the cryptographic inventory before the ATO package is submitted | Security Team | 2029-02-28, moved from 2028-12-31 by the AO on 2028-12-18 | POAM-2028-003 | Closed on 2029-02-28 |
| C4 | Close each of the board's open conditions to confirm a design on a live system before that component carries test traffic. Each monthly summary reports the standing from the open board conditions register | Security Team, with Ruth Castellanos, chief engineer | 2030-08-31, moved from 2030-05-31 by IATT-2028-EXT2 | None | Open |
| C5 | Send the AO the monthly continuous monitoring summary, with the POA&M and these conditions, and file each summary as its own eMASS record. Each summary states which components carry test traffic and that none has an open live confirmation. A correction to a sent summary is filed as its own dated record, and the summary as sent is kept unchanged | Security Team, Marcus Oyelaran, ISSM | 2030-08-31, moved from 2030-05-31 by IATT-2028-EXT2 | None | Open |
| C6 | Deliver a list of every open board condition at 2030-01-31, with the component each names and whether it carries test traffic. Stop and report any test traffic on a component with an open confirmation the day it is found | Marcus Oyelaran, ISSM, with Ruth Castellanos, chief engineer | 2030-01-31 | None | Closed on 2030-01-31, with the [Open Board Conditions](Open-Board-Conditions) list |
| C7 | Submit the complete ATO package through eMASS at least 14 days before the ATO decision | Marcus Oyelaran, ISSM | 2030-04-15 | None | Closed on 2030-04-15, with package PKG-2030-01 |
| C8 | Fund and close POAM-2028-004 and POAM-2028-005 by 2030-07-31. Dana Whitfield sends the named people and hours by 2030-06-14 | Security Team for POAM-2028-004, Platform Team for POAM-2028-005 | 2030-07-31, re-termed by ATO-2029 | Watches POAM-2028-004 and POAM-2028-005 | Open, awaiting the AO since 2030-07-03, on [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/c8-slip-reports.md) |
| C9 | Report a SAR slip past 2030-02-15 or a RAR slip past 2030-03-08 within five working days, and send any further extension request by 2030-04-16 | Marcus Oyelaran, ISSM | 2030-04-16 | None | Closed on 2030-04-15, with request IATT-2028-EXT2 |
| C10 | Record the 2029-06-30 end and the ratified period in the authorization record, and stop the check treating a pending request as carrying a condition past its due date | Marcus Oyelaran, ISSM | 2030-01-18 | None | Closed on 2030-01-15 |
| C11 | Send the AO a package addendum that closes each completeness shortfall and holds the ten items the decision on ATO-2029 lists, with a reissued RAR and a reissued Package Accuracy Attestation | Marcus Oyelaran, ISSM, with Jordan Ellery, PMO ISSE | 2030-07-31 | None | Open, awaiting the AO since 2030-07-31, on [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/c11-package-addendum.md) |
| C12 | Send the AO the full Continuous Monitoring Plan, versions 1.1 to 1.4 and the eight proposed changes, for decision | Marcus Oyelaran, ISSM | 2030-06-14 | None | Closed on 2030-06-26, with [the AO's decision](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/decision-c12-conmon-plan.md) approving version 2.0 from 2030-07-01 |
| C13 | If the addendum cannot reach the AO by 2030-07-31, send a request that names the cause and the party responsible | Marcus Oyelaran, ISSM | 2030-07-17 | None | Open, awaiting the AO since 2030-07-17, on [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/c13-request-rar-reissue.md) |
| C14 | Have an ISSO outside the work re-verify every POA&M closure since 2028-01-01 against its milestones and source records, and report each mismatch to the AO | Marcus Oyelaran, ISSM | 2030-07-15 | None | Closed on 2030-07-15, with [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/c14-mismatch-report.md) |
| C15 | Report any slip of the 13 items in ruling 8 in writing before the milestone's date. No date moves without the AO's written decision | Each item's owner, through Marcus Oyelaran, ISSM | 2030-08-31 | Watches the 13 items | Open |
| C16 | Send the AO the rules of engagement and window for the hands-on penetration test, then its report | Marcus Oyelaran, ISSM, with the SCA, Colette Marchetti | 2030-06-14 for the rules, 2030-07-19 for the report, moved from 2030-07-17 by AO-2030-07-D1 | None | Closed on 2030-07-19, with [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/t-conditions-notices.md) |
| C17 | Restore the March and April 2030 summaries as sent, and file each correction beside them with its own date | Marcus Oyelaran, ISSM | 2030-06-14 | None | Closed on 2030-05-31, with the corrections in [RK-1.8.2](https://github.com/jessestarkey/Kestrel/tree/main/evidence/RK/RK-1/RK-1.8/RK-1.8.2) |
| C18 | Tell the program manager and each team lead in writing that a second reporting breach ends the interim authorization to test | Marcus Oyelaran, ISSM | 2030-06-07 | None | Closed on 2030-06-07, with [the notice](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/c18-second-breach-notice.md) |
| K1 | Publish version 2.0 on the plan page, holding the accepted changes and amendments A1 to A4 and CMR-2030-05. Update Document Control, the Approval section, and the opening note to this decision | Marcus Oyelaran, ISSM | 2030-07-10 | None | Closed on 2030-07-08, with [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/k1-conmon-plan-2.0.md) |
| K2 | Record each decision in tools/conmon/reviews.yaml with its date, and correct the 2030 review's count | Marcus Oyelaran, ISSM | 2030-07-10 | None | Closed on 2030-06-30, with [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/c12-decision-recorded.md) |
| K3 | Send, with the addendum as item 7, each version 2.0 metric's standing. Name each metric whose producing tool has filed no live result, with the date it will report, tied to POAM-2030-023 where it applies | Marcus Oyelaran, ISSM, with Jordan Ellery, PMO ISSE | 2030-07-31 | None | Closed on 2030-07-31, with [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/k3-metric-standing.md) |
| T1 | The report of PT-2030-01 reaches the AO through eMASS by 2030-07-19, on the same day it reaches the lead assessor and the ISSM. This date does not move again, and a later report is a slip of C16 | Marcus Oyelaran, ISSM, with Colette Marchetti, the SCA's lead assessor | 2030-07-19 | None | Closed on 2030-07-19, with [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/t-conditions-notices.md) |
| T2 | Through the lead assessor, ask Tern Point to name at each daily check-in any finding it expects to rate Critical or High. Tell the AO in writing within one working day of each such notice, and route it to the owning team that day | Marcus Oyelaran, ISSM | 2030-07-11 | None | Closed on 2030-07-11, with [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/t-conditions-notices.md) |
| T3 | Within one working day of the report, send the AO a closure plan for each Critical or High finding. Name its owner and a closure date by 2030-07-31, or the date it goes to the Risk Acceptance Process | Marcus Oyelaran, ISSM | 2030-07-22 | None | Closed on 2030-07-22, with [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/t-conditions-notices.md) |
| T4 | Send the AO in writing by 2030-07-26 any Critical or High finding that cannot close by 2030-07-31, with the risk acceptance request or the component the program proposes to exclude | Marcus Oyelaran, ISSM | 2030-07-26 | None | Closed on 2030-07-26, with [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/t-conditions-notices.md) |
| T5 | File the SCA's written concurrence with Amendment 1. If the SCA objects to a change, testing under that change stops until the AO hears from the ISSM | Marcus Oyelaran, ISSM, with Colette Marchetti, the SCA's lead assessor | 2030-07-03 | None | Open, awaiting the AO since 2030-07-03, on [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/t-conditions-notices.md) |
| T6 | The report states each interconnection whose far side was not tested, and whether each TP-05 and TP-07 success reached only the marker or a blocked digest. File Tern Point's return or destroy certificate when it arrives | Marcus Oyelaran, ISSM | 2030-08-18 for the certificate, 2030-07-19 for the report statements | None | Open, awaiting the AO since 2030-08-18, on [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/t-conditions-notices.md) |

**Tracking.** The monthly POA&M review checks every condition. An item whose slip would reach its condition's due date goes to the AO before the date, since a lapsed condition ends the authorization. The check fails any open condition past its due date on the demo clock. A request the AO has not decided carries no condition past its date.

**Planned steps.** The authorization record gives each open condition its planned steps, each with an owner and a date. The check fails a step left open past its date, and a step marked done with a date after the clock.

| Condition | Step | Owner | Due | Done |
|---|---|---|---|---|
| C2 | File how the 2029 closure was verified against a backup baseline that contradicted it | Security Team | 2030-06-14 | 2030-06-12, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/c2-closure-verification.md) |
| C2 | If 2030-07-31 cannot be met, send the AO the reason and a date | Security Team | 2030-06-14 | 2030-06-12, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/c2-closure-verification.md) |
| C2 | Copy each root's OpenTofu state to US Gov Arizona and file the record of a spoke rebuild there, POAM-2028-002 milestone 4 | Platform Team | 2030-07-31 | 2030-07-25, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/RC/RC-2/RC-2.3/RC-2.3.2/state-copy-and-arizona-rebuild-2030-07.md) |
| C2 | Send the AO the record that C2 is met, as item 6 of the addendum under C11 | Security Team | 2030-07-31 | 2030-07-31, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/c11-package-addendum.md) |
| C4 | Establish the test traffic standing of each condition the open board conditions list shows as not shown, with each owning team | Security Team | 2030-03-15 | 2030-03-14, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/c4-test-traffic-data-call.md) |
| C4 | Send the AO every board condition still open on 2030-03-31, with its component and test traffic standing, from the open board conditions list | Security Team | 2030-04-07 | 2030-04-07, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/c4-open-conditions-report.md) |
| C4 | Report each open board condition's standing from the register in each monthly summary, June to August 2030 | Security Team | 2030-08-31 | Open |
| C5 | File the monthly summary for each of February to May 2030 beside that month's POA&M review, on or before the month's last day | Security Team | 2030-05-31 | 2030-05-31, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/RK/RK-1/RK-1.8/RK-1.8.2/summary-2030-05.md) |
| C5 | From the July 2030 summary, state in each row of a condition whose work is under way where that work stands, answering the AO's comment CM-2030-06-03 | Security Team | 2030-07-31 | 2030-07-31, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/RK/RK-1/RK-1.8/RK-1.8.2/summary-2030-07.md) |
| C5 | File the monthly summary for each of June to August 2030 on or before the month's last day, and any correction beside the summary it corrects | Security Team | 2030-08-31 | Open |
| C8 | Ask the AO in writing to confirm that POAM-2028-004 may keep its 2030-06-15 completion, or pull the completion in to 2030-05-31 | Security Team | 2030-02-14 | 2030-02-12, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/c8-slip-reports.md) |
| C8 | Ask the AO to choose between a funded date and a risk acceptance for both items | Security Team | 2030-06-14 | 2030-05-31, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/c8-slip-reports.md) |
| C8 | Send the AO the named people and hours that fund each item to 2030-07-31, from Dana Whitfield, program manager | Program Office | 2030-06-14 | 2030-06-12, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/c8-funding-record.md) |
| C8 | Send the AO the contract threat modeler's name and the contract action funding 240 hours to 2030-07-31, or the people who will do the work with their hours, answering CM-2030-06-02 | Program Office | 2030-07-03 | 2030-07-03, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/c8-funding-record-correction.md) |
| C8 | Ask the contracting officer for a contract modification that funds the 240 modeling hours | Program Office | 2030-07-03 | 2030-07-03, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/c8-funding-record-correction.md) |
| C8 | Report to the AO in writing, before 2030-07-31, that the ten products of POAM-2028-004 cannot be modeled by that date, with the cause and the date the program asks for | Security Team | 2030-07-31 | 2030-07-03, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/c8-slip-reports.md) |
| C8 | Confirm the interfaces of the ten products with the funded hours, so modeling starts on the day the contract modification is awarded | Platform Team | 2030-07-31 | 2030-07-24, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/c8-funded-work-2030-07.md) |
| C8 | Fix the eleven findings of POAM-2028-005, or take each still open to the Risk Acceptance Process as its own entry | Platform Team | 2030-07-31 | 2030-07-30, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/c8-funded-work-2030-07.md) |
| C11 | Item 7: send the full Continuous Monitoring Plan for the AO's decision under C12 | Security Team | 2030-06-14 | 2030-06-12, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/c12-conmon-plan-package.md) |
| C11 | Item 5: re-verify the restore tests of the source repository, the artifact registry, and the mission data lake under POAM-2030-028 | Security Team | 2030-06-28 | 2030-06-24, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/c11-item-5-restore-reverification.md) |
| C11 | Item 4: correct the SCTM under POAM-2030-008 and POAM-2030-030, with every Implemented row resting on a filed record | Security Team | 2030-06-30 | 2030-06-27, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.9/GV-5.9.2/sctm-corrections-2030-06.md) |
| C11 | Enter CCSD revision 1.2, which the AO approved on 2030-05-06, in the CCSD with a categorization reassessment, and rebase the SCTM on it | Program Office | 2030-06-30 | 2030-06-29, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.5/GV-5.5.3/2030.md) |
| C11 | Item 9: report the re-verification of every POA&M closure since 2028-01-01 under C14 | Security Team | 2030-07-15 | 2030-07-15, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/c14-mismatch-report.md) |
| C11 | Item 1: receive the report of the hands-on penetration test of production under C16 | Security Team | 2030-07-19 | 2030-07-19, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/t-conditions-notices.md) |
| C11 | Item 2: ask the SCA for RAR-2029-01 reissued on that test and on the live confirmations, and send the AO the request under C13 if it cannot reach the addendum | Security Team | 2030-07-24 | 2030-07-17, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/c13-request-rar-reissue.md) |
| C11 | Item 3: close each of the 26 flight safety and keys confirmations under POAM-2030-005, or name each component to exclude from production | Program Office | 2030-07-31 | 2030-07-31, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/c11-package-addendum.md) |
| C11 | Item 6: meet C2 | Platform Team | 2030-07-31 | 2030-07-31, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/c11-package-addendum.md) |
| C11 | Item 8: file a current STIG checklist and a credentialed ACAS result for each built asset in the flight safety and keys tier under POAM-2030-023, with the rest of the estate planned by date | Security Team | 2030-07-31 | 2030-07-31, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/c11-package-addendum.md) |
| C11 | Item 1: close each Critical or High finding of the hands-on test, or take it to the AO | Security Team | 2030-07-31 | 2030-07-22, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/t-conditions-notices.md) |
| C11 | Item 7: send each version 2.0 metric's standing under K3 | Security Team | 2030-07-31 | 2030-07-24, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/k3-metric-standing.md) |
| C11 | Item 10: sign the reissued Package Accuracy Attestation after the last addendum artifact is packaged | Program Office | 2030-07-31 | 2030-07-31, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/c11-attestation-reissued.md) |
| C11 | Send the addendum to the AO through eMASS | Security Team | 2030-07-31 | 2030-07-31, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/c11-package-addendum.md) |
| C13 | Send the AO the request to move the PT-2030-01 report to 2030-07-19, naming Tern Point's amended window as the cause | Security Team | 2030-07-17 | 2030-06-27, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/AP/AP-3/AP-3.5/AP-3.5.1/c13-request-pt-2030-01.md) |
| C13 | If the addendum or the hands-on test report cannot reach the AO on its date, send a request naming the cause and the party responsible | Security Team | 2030-07-17 | 2030-07-17, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/c13-request-rar-reissue.md) |
| C15 | Ask each owner of a milestone due by 2030-07-31 to confirm it or report its slip, and send any slip to the AO before its date | Security Team | 2030-07-31 | 2030-07-24, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/c15-slip-reports.md) |
| C15 | Report any slip of the 13 items to the AO in writing before the milestone's date | Security Team | 2030-08-31 | Open |
| T5 | Ask the SCA, through the lead assessor, for written concurrence with Amendment 1 | Security Team | 2030-07-03 | 2030-07-01, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/t-conditions-notices.md) |
| T5 | Tell the AO in writing that the SCA's concurrence is not on file by its date, and that no objection has been received | Security Team | 2030-07-03 | 2030-07-03, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/t-conditions-notices.md) |
| T6 | Confirm the report states each untested far side under change 1 and each TP-05 and TP-07 result under change 3 | Security Team | 2030-07-19 | 2030-07-19, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/t-conditions-notices.md) |
| T6 | Ask Tern Point, through the lead assessor, for its return or destroy certificate by 2030-08-18 | Security Team | 2030-08-18 | 2030-08-12, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/t-conditions-notices.md) |
| T6 | Tell the AO in writing if the certificate has not arrived by 2030-08-18 | Security Team | 2030-08-18 | 2030-08-18, [the record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-5/GV-5.7/GV-5.7.3/t-conditions-notices.md) |

**Amendment.** On 2028-12-11 the AO moved condition C2 to 2029-02-28, accepting the steering committee's recommendation GOV-2028-015. POAM-2028-002's failover exercise had slipped to 2029-02-09, after the original date. The AO will grant no further move, and each monthly report shows the item's milestones against the new date until the exercise is done.

On 2028-12-18 the AO moved condition C3 to 2029-02-28 on the same terms, accepting the steering committee's recommendation GOV-2028-018. POAM-2028-003's replacement milestone had slipped to 2029-02-15, after the original date.

**Extension.** The authorization ended on 2029-06-30 by its own terms. The ISSM's request of 2029-06-18 went undecided until 2030-01-08, when the AO granted it to 2030-05-31 rather than the 2030-06-30 requested. The AO set the end by the SCA's expected dates for the SAR and the RAR, with a margin, rather than by the latest POA&M completion. The scope, connections, exclusions, data, and delegation stay as first granted.

The AO ratified the testing from 2029-07-01 to 2030-01-07 as a lapse, not as a continuous authorization. From this decision on, an extension request reaches the AO at least 45 days before the end it would extend. If the AO has not decided by an end date, the ISSM stops new test traffic that day and tells the AO in writing. Components already carrying test traffic then run only for monitoring until a decision arrives.

**Further extension.** The package went to the AO on 2030-04-15 without a penetration test, which R-1 of the SCA's Risk Assessment Report makes a condition of any ATO. The test cannot report before 2030-05-29, so the ISSM sent IATT-2028-EXT2 the same day, 46 days before the current end. It asks for an end of 2030-08-31 with the scope and open conditions unchanged. The AO granted it in full on 2030-05-06, since the program sent it on time and the test's delay came from the provider and the SCA.

The same decision found the package incomplete on four shortfalls, ten working days after its staff's answer was due on 2030-04-22. It approved CCSD revision 1.2, unless the SCA objected by 2030-05-20, and the records hold no objection. It confirmed POAM-2028-004's completion of 2030-06-15 on the request of 2030-02-12, and re-termed C4, C5, and C8 to 2030-08-31. It added C11 to C13. A further extension is weighed only for a shortfall from a party outside the program, on a request that reaches the AO by 2030-07-17.

**The deferred ATO decision.** On 2030-05-31 the AO deferred the ATO on PKG-2030-01, since AGG-1 of RAR-2029-01 stays High in the flight safety and keys tier. The interim authorization to test runs meanwhile. The AO recorded a breach of C8, since both 2030-05-15 milestones were reported late and the report of 2030-03-26 was wrong. It chose a funded date of 2030-07-31 for both items rather than a risk acceptance, which supersedes the confirmation of 2030-06-15.

The AO ruled that PT-ASR-2030-01 does not count toward CA-8, since no tester touched a live system. It reopened C2 from 2030-04-15, due 2030-07-31, and moved POAM-2028-002's fourth milestone to that date. It carried the 13 items completing after 2030-08-31 under C15, and set C14 to C18. The check holds each AO decision on a watched item to the date it allows, and fails a second breach while the authorization stands.

**June 2030.** The ISSM told the program manager and each team lead of the second-breach term on 2030-06-05, and C18 closed on 2030-06-07. The program manager's funding record for C8 and the full Continuous Monitoring Plan for C12 went to the AO on 2030-06-12, and the rules of engagement for PT-2030-01 the same day. A [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/check_page.py) in the Validate infrastructure workflow now holds this page's tables to the authorization record, under POAM-2030-025.

**The Continuous Monitoring Plan.** The AO decided the full plan on 2030-06-26, the ninth working day after receipt, and the decision reached the ISSM on 2030-06-30. It approves version 2.0, built from version 1.4 with all twelve proposed changes, amendments A1 to A4, and the AO's own Recovery metric, CMR-2030-05. Version 1.0 stays in force through 2030-06-30, and version 2.0 governs from 2030-07-01. The AO found both of C12's steps met on time, recorded no breach, and closed C12 on the decision date. It set conditions K1 to K3, and the ISSM recorded each decision in the review register on 2030-06-30, closing K2. K1 publishes version 2.0 on the plan page by 2030-07-10, and K3 sends each metric's standing with the addendum. The June summary was filed before the decision arrived, so [a correction](https://github.com/jessestarkey/Kestrel/blob/main/evidence/RK/RK-1/RK-1.8/RK-1.8.2/summary-2030-06-correction.md) sits beside it.
