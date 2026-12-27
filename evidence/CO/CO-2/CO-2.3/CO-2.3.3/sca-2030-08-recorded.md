# CO-2.3.3 SCA-2030-08, Recorded

> **Notional system.** KESTREL is fictional. This record shows how a program enters an assessor's answers in its registers, closes the items whose findings the assessor retired, and reopens a closure the assessor declined.

| Field | Value |
|---|---|
| Delivery | [SCA-2030-08](../CO-2.3.2/delivery-sca-2030-08.md), filed unchanged with [its data](../CO-2.3.2/delivery-sca-2030-08.yaml) |
| Also delivered | [RAR-2029-01 Revision 1](../../../../RK/RK-1/RK-1.7/RK-1.7.1/delivery-rar-2029-01-r1.md), with [its data](../../../../RK/RK-1/RK-1.7/RK-1.7.1/delivery-rar-2029-01-r1.yaml) |
| Received | 2030-08-28, on the demo clock |
| Recorded | 2030-08-30 |
| Recorded by | Marcus Oyelaran, ISSM, with Priya Raman and Kendra Voss, ISSOs |
| Registers | `tools/compliance/audits.yaml`, `tools/compliance/assessments.yaml`, `tools/authorization/deliveries.yaml`, `tools/poam/poam.yaml`, and `tools/risk/register.yaml` |

## What the SCA Delivered

The SCA answered six items on 2030-08-28 by examination of records alone. It reissued the RAR 35 days after its due date, and it reports its own four misses to the AO in Section 11 of the delivery.

| Item | Subject | The SCA's result | Where the program recorded it |
|---|---|---|---|
| 1 | RAR-2029-01 reissued | Delivered. AGG-1 falls to 2 x 5 Moderate | `deliveries.yaml` as RAR-2029-01-R1, and the risk register |
| 2 | ASR-2030-02-F01 | Retired, with all six terms met, term 4 in substance | `audits.yaml`. POAM-2030-028 was already Completed |
| 3 | ASR-2030-03-F01 | Retired | POAM-2030-038 closed on 2030-08-30 |
| 3 | ASR-2030-03-F02 | Retired | POAM-2030-039 closed on 2030-08-30 |
| 3 | ASR-2030-03-F03 | The board's decision accepted, and the finding stays open to 2030-10-31 | POAM-2030-040 stays Ongoing |
| 4 | Amendment 1 to ROE-2030-01 under T5 | Concurrence with all five changes, effective from 2030-06-27 | T5 closed as met in `iatt.yaml` under the AO's ruling |
| 5 | Nine closures sent for acceptance | Eight accepted and POAM-2028-005 declined | POAM-2028-005 reopened on 2030-08-30 under A2 |
| 6 | Recommendation on the ATO decision | Authorize with conditions for one year | The AO's decision of 2030-08-30, in `ato.yaml` |

## The Closures the SCA Retired

Kendra Voss verified POAM-2030-038's closure on 2030-08-30. She took no part in the vendor review filings, and she read the SCA's retirement against `evidence/ID/ID-1/ID-1.2/ID-1.2.6/vendor-reviews-2029-07-to-2030-08.md`. The item's last milestone is done on 2030-08-28, the date of the retirement.

Priya Raman verified POAM-2030-039's closure on 2030-08-30. She works in the ISSM's office, outside the Logging Administrators who own the fix, and she read the retirement against `evidence/DI/DI-3/DI-3.3/DI-3.3.3/storagegrid-audit-collection-2030-08.md` and CCB-2027-214. The same record disclosed the five closed listeners that ASR-2030-04-F02 now raises, which a new item carries.

## The New Findings

| Finding | Severity | Route | Item |
|---|---|---|---|
| ASR-2030-04-F01, POAM-2028-005's closure rests on records the repository does not show | Medium | Reopen POAM-2028-005, and a new item for the reported closure and the attestation | POAM-2028-005 reopened, and POAM-2030-042 opened on 2030-08-30 |
| ASR-2030-04-F02, five syslog listeners closed at the forwarders' host firewall | Medium | New item | POAM-2030-043, opened by lane Y, with RISK-2030-016 |
| ASR-2030-04-F03, POAM-2028-002 marks a milestone done with no record | Low | A correction on POAM-2028-002 | POAM-2030-044, opened by lane Y |

## The Reissued RAR

Revision 1 re-scores AGG-1 from 3 x 5 High to 2 x 5 Moderate, and AGG-3 from 3 x 4 to 1 x 4 Low. AGG-2 stays 2 x 5 Moderate. The aggregate is Moderate, but only with every AI use case out of operational use, the four excluded components out of production, and the AO's decision on ruling 3.

The register takes each re-score on 2030-08-30. RISK-2030-011 moves to 2 x 5, RISK-2030-001 to 1 x 5, and RISK-2030-013 to 3 x 4. ASR-2030-04-F02 opens RISK-2030-016 at 3 x 4 in the flight safety and keys tier.

| Condition | What it asks | Owner | Due | Carried by |
|---|---|---|---|---|
| R1-1 | Sample five of the 22 key tier confirmations on the live system | Colette Marchetti, with Imogen Thrale | 2030-09-26 | A6 |
| R1-2 | Fix TPF-2030-001 for GitLab, Artifactory, and Pomerium, and retry the replay | Owen Pritchard, Platform Team lead | 2030-09-30 | A4 |
| R1-3 | State from Splunk's index history what reached it from the five closed listeners, and re-run each detection that reads them | Marcus Oyelaran, ISSM, with the Logging Administrators | 2030-09-30 | A5 |
| R1-4 | Cover the session replay and share mount techniques, shown by a replay that raises an alert | Security Team | 2030-10-31 | A10 |
| R1-5 | The AO decides how ruling 3 applies to the ten unmodeled products | The government AO | Before the ATO decision | Met on 2030-08-30 in Section 3.7 of the decision, carried by A1 |

## The SCA's Reading for CA-8

The SCA reads PT-2030-01 as counting toward CA-8 and CA-8(1) for internal paths TP-01 to TP-08. The external perimeter block does not count as a test from an untrusted origin. The AO ruled on the same lines on 2030-08-30, and the SCTM takes the AO's ruling.

## The 2030-Q3 Evidence Requests

The privileged access request was due 2030-08-21 and the SCA sent it on 2030-08-28, seven days late. The key request went on its date of 2030-08-28. The assessment calendar records both, and neither cycle's fieldwork moves.

## The Program's Answers to the Observations

| Observation | The program's answer |
|---|---|
| O-1 | The C14 account of 2030-07-14 carries a dated supplement of 2030-08-30 that states when the program received the six terms, in `evidence/CO/CO-2/CO-2.2/CO-2.2.3/c14-account-supplement-2030-08-30.md` |
| O-3 | Any later re-verification of POAM-2030-011 goes to a verifier other than Kendra Voss, Priya Raman, or Tomás Herrera |
| O-5 | POAM-2030-040 carries a dated correction of 2030-08-30 that takes the three dates of the board's condition on CCB-2027-211, which the F03 record states. The board's dates stand, so the F03 record is unchanged |
| O-7 | Condition A11 carries the November exercise with US Gov Virginia unreachable |
| O-8 | Condition A18 carries the provider route for RT-2029-01, due 2030-10-31 |

Observation O-2 waits on the five live samples under A6. Observations O-4 and O-6 are recorded here as the SCA states them, and this record changes neither record they name.
