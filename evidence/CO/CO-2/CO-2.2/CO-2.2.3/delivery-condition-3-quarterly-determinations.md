# Condition 3: Quarterly Key Management and Privileged Access Determinations

> **Notional system.** KESTREL is fictional. This record shows what an assessor's quarterly key management and privileged access determinations hold.

| Field | Value |
|---|---|
| Party | The Independent Assessment Branch (notional), the SCA |
| Assessors | Imogen Thrale for key management and Anselm Varga for privileged access, under lead assessor Colette Marchetti (all notional) |
| Cycles | quarterly-keys and quarterly-privileged, for 2029-Q3, 2029-Q4, and 2030-Q1 |
| Delivery date | 2030-03-27, four days before the due date |
| Delivered to | The government AO and ISSM Marcus Oyelaran |
| Answers | Condition 3 of the AO's decision of 2029-12-23 on SAP-2029-01-R1 |

## Result

The six key controls other than SC-23 are satisfied in each of the three quarters, and so are all six privileged access controls. SC-23 is other than satisfied in every quarter, on the weakness already open as POAM-2029-002. No new finding comes from these cycles.

## The Late Quarters

The 2029-Q3 cycles were due on 2029-09-30 and the 2029-Q4 cycles on 2029-12-31. Both are late, because the branch named no assessor for them until 2029-12-27. The ISSM reported the 2029-Q3 cycles to the government AO on 2029-12-18.

As the revision set, both late quarters are assessed by examination only. A late test cannot show how a control ran in a quarter already past, so the assessors read the quarter's own operating records instead. Each determination names those records.

## Method

- **Examine.** Each assessor read the build records the SCTM links for each control, and every operating record filed in the quarter. The tables below name them.
- **Re-run checks.** The branch re-ran 136 of the program's checks for cryptography, identity, AI, backup, and penetration testing on a copy of the repository at its 2029-12-31 state. All passed. The branch used them for all three quarters, since they test the configuration as the repository last holds it.
- **Live test, 2030-Q1 only.** The plan tests the 2030-Q1 cycles live. No live test result is recorded in the evidence repository, so no live step is claimed below.

## Key Management, Imogen Thrale

| Control | 2029-Q3, late, examination only | 2029-Q4, late, examination only | 2030-Q1 |
|---|---|---|---|
| SC-8 | Satisfied. TLS on every internal and external path, and the datalink encryption, as the build records hold them (DA-2.2.2, DA-2.2.3, DA-2.3.1, NE-2.8.1, NE-2.8.2). No record shows a change in the quarter. | Satisfied. Same build records. The gateway and mesh configuration checks pass. | Satisfied. Same configuration, as the repository holds it on 2029-12-31. |
| SC-8(1) | Satisfied. Cryptographic protection in transit rests on the same build records, with FIPS 140-3 modules named for each path. | Satisfied. Same. | Satisfied. Same. |
| SC-12 | Satisfied. Vault tiers and key ownership were last reviewed in 2029 (DA-3.3.2 on 2029-04-10, DA-2.5.1 and DA-2.5.2 on 2029-03-19). No key event in the quarter changed a tier. | Satisfied. The key inventory review of 2029-10-30 (DA-3.2.1) found every use in the inventory. The encryption by label review of 2029-11-20 (DA-2.1.1) left the zone keys as set. | Satisfied. No key record falls after 2029-12-31. The determination rests on the Q4 state and the checks re-run. |
| SC-12(1) | Satisfied. Escrow is in place (DA-3.5.1 to DA-3.5.3). The quarter has no rehearsal, and none was due. | Satisfied. The escrow rehearsal of 2029-10-11 (DA-3.5.4) recovered every escrowed class at the alternate site. | Satisfied. Same as Q4. The next rehearsal is not due in the quarter. |
| SC-13 | Satisfied. Only FIPS 140-3 validated modules are named (DA-3.1.1 to DA-3.1.3). The cryptographic checks pass. | Satisfied. Same. The CNSA 2.0 plan review of 2029-10-31 (DA-3.2.2) moved the signing key wave to mid-2030, which Observation O-4 notes. | Satisfied. Same as Q4. |
| SC-17 | Satisfied. Certificates come from approved authorities, with issuance and renewal under the build records (DA-3.7 to DA-3.9, ID-3.4.2). | Satisfied. Same. The provider authorization check of 2029-10-05 (GV-5.12.3) found every authorization current. | Satisfied. Same as Q4. |
| SC-23 | Other than satisfied. The Confluence session cookie is not bound to its device, under POAM-2029-002. | Other than satisfied. Same, still Ongoing. | Other than satisfied. Same, with completion scheduled for 2030-05-31. |

## Privileged Access, Anselm Varga

| Control | 2029-Q3, late, examination only | 2029-Q4, late, examination only | 2030-Q1 |
|---|---|---|---|
| AC-6(1) | Satisfied. The backup platform review of 2029-09-24 (RC-2.1.1) matched every console role and safe member to the register. | Satisfied. The review of 2029-12-18 (RC-2.1.1) matched every role, and no checkout fell outside an approved change. | Satisfied. No 2030-Q1 review is in the records. The Q4 state stands. |
| AC-6(2) | Satisfied. Separate administrator accounts are built (ID-4.2.3, ID-4.2.4). The quarterly privileged access review removed no one (infra/identity/access-reviews/). | Satisfied. Same. The Q4 review removed no one. | Satisfied. Same as Q4. |
| AC-6(5) | Satisfied. Privileged roles are defined per tier (ID-4.1.1 to ID-4.1.3). The access review instance of 2029-07-17 (ID-1.9.4) closed on time. | Satisfied. The instance of 2029-10-16 (ID-1.9.4) closed on time. | Satisfied. The 2030-01-04 instance is not in the records. |
| AC-6(9) | Satisfied. Privileged function use is logged (DA-3.6.2), and the monthly AMP reconciliations ran (ID-5.2.1). | Satisfied. Same. The 2029-12 reconciliation found no variance. | Satisfied. Same as Q4. |
| AC-6(10) | Satisfied. Non-privileged users cannot run privileged functions (ID-4.1.3). The break-glass test of 2029-09-20 (ID-4.6.5) passed every check. | Satisfied. The break-glass test of 2029-12-13 (ID-4.6.5) passed every check. | Satisfied. The 2030-Q1 test is not in the records. |
| IA-2(1) | Satisfied. Phishing-resistant MFA for privileged accounts is built (ID-2.1.1, ID-2.1.2, ID-2.1.4, ID-2.1.6). The identity checks pass. | Satisfied. Same. | Satisfied. Same. |

## Notes on the Quarters

- **2029-Q3, AMPV-2029-006.** The KESTREL-Logging privileged safe let a member retrieve its credential with no approver from 2029-08-14. The monthly reconciliation found it on 2029-08-29, and it closed the next day. The control worked as designed, since the reconciliation is the detecting control. The assessor did not find a record of whether anyone retrieved the credential in that window, so it stays SAR Observation O-2.
- **2029-Q4, CNSA 2.0.** The transition plan review moved the signing key wave from the end of 2029 to mid-2030, leaving six months of margin. This does not change SC-13 today, but it is SAR Observation O-4.
- **2029-Q4, the registry filestore.** The model artifact encryption review of 2029-12-16 left one placement pending confirmation on the instance. That is SC-28(1), outside these tiers, and the SAR covers it.
- **krbtgt rotation.** The rotation of 2029-10-27 (ID-1.5.4) ran at 175 days, inside its 180-day limit.

## What Falls Short for 2030-Q1

The 2030-Q1 determinations above rest on examination and re-run checks, not on the live tests the plan names. The repository's records end on 2029-12-31, so they hold no 2030-Q1 operating record either. Those records include the break-glass test, the backup platform review, and the access review instance that opened on 2030-01-04.

The branch therefore delivers the 2030-Q1 determinations on time, and reports the shortfall under the revision's slip-reporting term. It will confirm each one against the quarter's operating records, and test SC-8, SC-23, AC-6(10), and IA-2(1) live, by 2030-04-30. A determination that changes on that evidence is reissued to the AO and the ISSM the same week.
