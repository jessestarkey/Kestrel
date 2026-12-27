# Cyber Readiness Inspection Follow-Up: KESTREL, CRI-2030-014

> **Notional system.** KESTREL is fictional. This record shows what an inspection team's follow-up decision on a program's closure evidence holds.

| Field | Value |
|---|---|
| Inspection | CRI-2030-014 (notional) |
| Follow-up date | 2030-06-30 |
| From | A notional cyber readiness inspection team, described generically |
| Team lead | Lt Col Adaeze Brennan, inspection team lead (notional) |
| To | Dana Whitfield, KESTREL program manager |
| Copy | Marcus Oyelaran, ISSM, and the government AO |
| Answers | The program's response of 2030-05-30 (`evidence/CO-3.2.3/response-cri-2030-014.md`) and the closure evidence sent on 2030-06-27 |
| Results report | `evidence/CO-3.2.3/delivery-results-cri-2030-014.md`, of 2030-05-24, overall Marginal |

## 1. Summary

We read the closure evidence for each open finding against the corrective action in our report. We also read the records it cites and ran three of the program's checks on the committed repository.

| Finding | Severity | Decision | Date |
|---|---|---|---|
| CRI-2030-014-F01 | CAT II | Closed on the results report, with no change | 2030-05-24 |
| CRI-2030-014-F02 | CAT II | Stays open, due 2030-07-31, with the program's reading corrected | 2030-06-30 |
| CRI-2030-014-F03 | CAT II | Retired with a note | 2030-06-30 |
| CRI-2030-014-F04 | CAT III | Retired with a note | 2030-06-30 |
| CRI-2030-014-F05 | CAT III | Retired | 2030-06-30 |

This follow-up does not change the overall result of Marginal. That result stands until the next inspection, and F02 is the finding that kept it there.

## 2. CRI-2030-014-F02: STIG and ACAS Results

**Decision.** The finding stays open, and its due date of 2030-07-31 stands. The program reads F02 as open only until its CAT I and CAT II entries arrive in July. That reading is incomplete, so we correct it below.

**What the program filed.** The June filing gives one checklist and one scan row for each built asset class (`evidence/DI-5.4.1/stig-and-acas-2030-06.md`). The weekly ACAS scan of 2030-06-24 covered 59 hosts with credentials. The APIC cluster and the StorageGRID grid were scanned without credentials, as the filing itself records. Every checklist and scan result is marked Notional.

**Why it stays open.** We found four gaps between the filing and the corrective action.

1. Our corrective action asked for a checklist for each built asset. POAM-2030-023 narrowed that to each built asset class, and we did not agree to the change. For example, the filing reports 33 RHEL 9 hosts scanned but files one RHEL 9 checklist, for `dc-rfs-01`.
2. Only the RHEL 9 checklist is a full checklist. It carries 445 rules, all reviewed (`evidence/DI-3.1.2/dc-rfs-01-rhel9-stig.cklb`). The other nine carry 5 to 10 rows each, with one row marked not reviewed for the rest of the STIG. Examples are `evidence/DI-3.1.2/dc-ca-01-windows-server-2022-stig.cklb` and `evidence/NE-1.2.1/dc-apic-01-aci-ndm-stig.cklb`.
3. The RHEL 9 checklist shows six open CAT I rules and one open CAT II rule. POAM-2030-033 carries RHEL-09-255064 and RHEL-09-255070, and POAM-2030-034 carries RHEL-09-433016 and the Windows allow-listing row. The other four CAT I rules, RHEL-09-231190, RHEL-09-255065, RHEL-09-255075, and RHEL-09-215105, rest on CCB-2027-018 and CCB-2027-098. A board deviation is not an AO risk acceptance, and neither decision appears in `tools/risk/acceptances.yaml`.
4. The APIC cluster and StorageGRID have no credentialed result, so the corrective action is not met for those two classes.

**What closes it by 2030-07-31.** File a full checklist for each built asset, or a STIG Manager export that lists every built asset with its full rule results. File a credentialed ACAS result for APIC and StorageGRID, or a dated alternative the ISSM accepts in writing. Enter the four deviation CAT I rules on the POA&M, or show the government AO's acceptance of each. Enter any CAT I or CAT II result the full checklists reveal. POAM-2030-033 and POAM-2030-034, entered on 2030-06-29, count toward this action, and their own later dates are acceptable.

## 3. CRI-2030-014-F03: The Directive Register

**Decision.** Retired with a note, as of 2030-06-30.

**Why it retires.** The register now holds 70 entries, received from 2028-02-16 to 2030-06-18 (`infra/vpmp/directives.yaml`). We read every entry. Each month from February 2028 to June 2030 has at least one entry, and each entry has a ticket, a report date, and a status. No compliant entry was met after its compliance date, and no not applicable entry names an affected asset. The two open entries, 2030-A-0006 and 2030-B-0004, are inside their compliance dates of 2030-07-16 and 2030-07-30. We ran `infra/vpmp/check_records.py`, and it reported 70 directives tracked to their own dates. Rule 6 now fails a month with no entry, which closes the gap that let the register stop in 2028.

**The note.** Three points weaken the record, though none of them reopens the finding.

1. The ticket numbers do not fit the claim that each ticket opened the day its notice arrived. Notices from April 2028 onward carry SEC-3001 to SEC-3063, yet a January 2029 board record cites SEC-2140 (`evidence/GV-1.5.3/2029-01.md`). Within June 2030, SEC-3063 was received before SEC-3061. The register should state whether these numbers were assigned during the reconciliation.
2. The compliance dates rest on patch records and weekly scans that the reconciliation does not cite. Before June 2030, those scan results are Notional, which is the basis of F02. The register records compliance, but the repository does not yet demonstrate it for the historical entries.
3. The reconciliation's tally table sums to 67, while the register holds 70 (`evidence/DI-4.8.8/reconciliation-2030-06.md`). The difference is the three original entries, which the table leaves out without saying so.

A register that again falls behind the notices issued would return as a repeat finding at the next inspection.

## 4. CRI-2030-014-F04: Four Evidence Gaps

**Decision.** Retired with a note, as of 2030-06-30. POAM-2030-008 and POAM-2030-030 both closed on 2030-06-27 (`tools/poam/poam.yaml`, `evidence/GV-5.9.2/sctm-corrections-2030-06.md`).

**Why it retires.** Our revised corrective action asked for a dated record or a dated revision for each of the four controls. Each re-tagged record now carries a revision line dated 2030-06-10 that names the controls added and the re-tag date. These are `evidence/ID-1.2.1/README.md`, `evidence/ID-1.2.2/README.md`, `evidence/ID-1.2.3/README.md`, and `evidence/ID-4.4.3/README.md`. AC-18(1) now appears on `evidence/NE-2.8.1/README.md` and `evidence/NE-2.8.2/README.md`, each with the same dated revision line. The program's verifier reran the `year-1-2029` completeness report on 2030-06-27 and reported none missing.

**The note.** We could not rerun the completeness report ourselves. On the repository we read, the evidence check fails on 73 cycle records whose Issue field still reads ISSUE-PENDING, such as `evidence/RK-3.1.2/2030-06.md`. The report will not run while that check fails. We therefore checked the four controls against their records directly. The program should send us the report output once those June cycle issues close.

We also note a mapping change for the SCA to judge. The SADD still claims AC-18(1) under NE-1.8, while the SCTM holds it at NE-2.8 until the next SADD revision (`docs/05-sctm/index.md`, `docs/03-sadd/04-network-and-environment.md`). The evidence check now accepts a control that the SCTM's held-control list names, even where the SADD does not claim it there. That loosens the tie to the SADD claims that our observation CRI-2030-014-O03 credited. The NE-2.8 bench results that support AC-18(1) are also Notional.

POAM-2030-030 answers ASR-2030-01-F10, not this finding. We read it only because the closure record pairs the two items.

## 5. CRI-2030-014-F05: Two Pages and Their Records

**Decision.** Retired, as of 2030-06-30.

**Why it retires.** CMP Section 3 now records the upgrade to PostgreSQL 17 on 2029-03-13, the closure of ACC-2028-004 on 2029-03-16, and the move to PostgreSQL 18 on 2029-10-23 (`tools/github/wiki/Configuration-Management-Plan.md`). That text agrees with `tools/risk/acceptances.yaml`. The new check, `tools/authorization/check_page.py`, holds the IATT page's Ends row and both tables to `tools/authorization/iatt.yaml`. It runs in `.github/workflows/validate.yml` beside its test. We ran it on the committed page, and it reported 18 conditions and 35 planned steps matching the record.

**Remarks.** The check does not read the page's prose paragraphs, as the closure record states (`evidence/GV-5.7.3/poam-2030-025-closure.md`). We accept the monthly POA&M review as the control for that prose. The CMP revision history dates the correction 2030-05-28, while the response and POAM-2030-025 date it 2030-05-30. The program should reconcile those two dates.

## 6. What We Could Not Judge

The STIG checklists, the scan counts, the IAVM notices, and the NE-2.8 bench results are all marked Notional. We judged whether the records meet the corrective actions, not whether a live system would show the same results. We could not rerun the completeness report, for the reason given under F04.

## 7. Next Steps

The program sends the F02 closure evidence to the team lead by 2030-07-31. We retire F02 on our own record only after we accept that evidence. The F04 completeness report output may follow on the same date. The program records these decisions against POAM-2030-023, POAM-2030-024, POAM-2030-008, and POAM-2030-025 through CO-3.2.3.

Lt Col Adaeze Brennan, inspection team lead (notional), 2030-06-30
