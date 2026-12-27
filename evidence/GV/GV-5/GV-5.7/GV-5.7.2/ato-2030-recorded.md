# GV-5.7.2 ATO-2030, Recorded

> **Notional system.** KESTREL is fictional. This record shows how a program enters an authorizing official's ATO decision in its registers, closes the interim authorization the decision ends, and starts work on each condition the decision sets.

| Field | Value |
|---|---|
| Decision | [ATO-2030](decision-ato-2030.md), filed unchanged with [its data](decision-ato-2030.yaml) |
| Decided | 2030-08-30, on the demo clock, by the government AO |
| Received | 2030-08-30, by Marcus Oyelaran, ISSM |
| Recorded | 2030-08-30 |
| Recorded by | Marcus Oyelaran, ISSM, with Jordan Ellery, PMO ISSE |
| Registers | `tools/authorization/ato.yaml`, `tools/authorization/iatt.yaml`, `tools/authorization/adjudication.yaml`, `tools/poam/poam.yaml`, `tools/risk/register.yaml`, `tools/risk/acceptances.yaml`, `tools/governance/steering.yaml`, and `threat-models/register.yaml` |

## What the AO Decided

The government AO authorized KESTREL to operate with conditions, from 2030-08-30 to 2031-08-31. The term is one year rather than three because of the inaccurate reports the AO found. The aggregate risk the AO accepts is Moderate, and only for the scope the decision states.

The decision keeps nine components or uses out of production scope as exclusions E1 to E9. Hold point H1 keeps every fielded aircraft, live mission, and fielded release out of operation until the AO releases it in writing. The decision sets conditions A1 to A20, and A7, A14, and A15 are standing terms.

The AO declined a further interim authorization to test, which the SCA had offered as an alternative. The decision ends IATT-2028-EXT2 on 2030-08-30, the day before its end date.

## What the Program Recorded

| Register | Entry |
|---|---|
| Authorization record | `tools/authorization/ato.yaml` holds the term, the scope, exclusions E1 to E9, hold point H1, the connections, the six risks accepted by name, the rulings on items 1a to 9, the four RHEL 9 deviations, and conditions A1 to A20 with their owners, dates, and plan steps. `check_ato.py` holds the record to the decision |
| Interim authorization record | `iatt.yaml` shows the interim authorization ended on 2030-08-30 by ATO-2030, with the further interim authorization refused. C2, C11, C13, T5, and T6 are closed as met, and C8 is closed as not met. C4, C5, and C15 are closed as carried into A8, A15, and A14. The two inaccurate reports the AO found are recorded, with no notice issued |
| Adjudication log | ATO-2030 determined on 2030-08-30, ending 2031-08-31, with its terms in `ato.yaml`. ATO-2029 stays as the record of the deferral, decided as ATO-2030 |
| POA&M | POAM-2028-005 reopened on 2030-08-30 under A2. POAM-2028-004 takes A1's funding milestone, due 2030-09-13. POAM-2030-018 takes the AO's acceptance of 2030-09-15 |
| Risk register | RISK-2030-011 re-scored 2 x 5 Moderate and RISK-2030-001 re-scored 1 x 5 Low under A20. RISK-2030-013 re-scored 3 x 4 as the reissued RAR scores it. Each risk the AO accepts by name carries the AO's date |
| Risk acceptances | ACC-2029-002 kept in force to 2030-12-18, for development and test only, as Section 11.2 decides |
| Steering committee | GOV-2029-024 to GOV-2029-026 re-dated to 2030-10-31 on the AO's concurrence, with its three conditions |
| Threat model register | TM-012 to TM-018 due 2030-10-16, and TM-002 to TM-004 due 2030-10-31, as Section 3.7 grants |
| SCTM | CA-8 credited in part and CA-8(1) credited for PT-2030-01, as ruling 6 decides |
| Compliance Program Plan | Sections 2 and 3 approved with changes CP-1 to CP-5, effective 2030-08-30, with the changes due 2030-09-30 |

## The Plan Steps Done on the Decision Date

Four plan steps were done on 2030-08-30, ahead of their dates. Each is recorded here because the step's own work is this record.

| Condition | Step | Done |
|---|---|---|
| A2 | POAM-2028-005 reopened with three milestones that answer ASR-2030-04-F01, each due 2030-09-30 | 2030-08-30 |
| A7 | The ISSM told every team lead in writing that no fielded aircraft, live mission, or fielded release runs until the AO releases H1 | 2030-08-30 |
| A13 | The SSP's authorization statements now state that ATO-2030 is in force, with its exclusions and hold, and that the interim authorization ended | 2030-08-30 |
| A14 | The ISSM told the program manager and each team lead in writing that a further inaccurate report can end the authorization, and that each met or closed statement cites a dated verification by a person outside the work | 2030-08-30 |

The ISSM's notice of 2030-08-30 to Dana Whitfield, program manager, and to each team lead reads as follows. "KESTREL is authorized to operate under ATO-2030 until 2031-08-31. Hold point H1 keeps every fielded aircraft, live mission, and fielded release out of operation until the AO releases it in writing. Exclusions E1 to E9 keep their components out of production. Every statement to the AO that an item is met or closed must cite a dated verification by a person outside the work, and the sender reads the cited record first. A further inaccurate report to the AO is grounds to end the authorization on notice."

## What Waits

Each condition still open has its next date in `ato.yaml`. The nearest are the firmware house confirmation under A18, due 2030-09-04, and the reopening and filings under A3 and A17, due 2030-09-06. The funding record under A1 is due 2030-09-13, and the attestation reissue under A12 is due 2030-09-15.

The AO set no date for its own answer to the H1 release, beyond ten working days of the ISSM's request. The ISSM asks only once A3, A4, A5, and A6 are met.
