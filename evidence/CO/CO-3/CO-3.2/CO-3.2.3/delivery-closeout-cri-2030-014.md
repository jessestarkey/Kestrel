# Cyber Readiness Inspection Closeout Review: KESTREL, CRI-2030-014

> **Notional system.** KESTREL is fictional. This record shows what an inspection team's closeout review of a program's remaining findings holds.

| Field | Value |
|---|---|
| Inspection | CRI-2030-014 (notional) |
| Review date | 2030-08-27 |
| From | A notional cyber readiness inspection team, described generically |
| Team lead | Lt Col Adaeze Brennan, inspection team lead (notional) |
| To | Dana Whitfield, KESTREL program manager |
| Copy | Marcus Oyelaran, ISSM, and the government AO |
| Answers | The F02 closure evidence sent on 2030-07-30 (`evidence/DI-5.4.1/stig-and-acas-2030-07.md`), and the program's answers to our notes of 2030-06-30 (`evidence/CO-3.2.3/response-followup-cri-2030-014.md`) |
| Earlier records | Results report of 2030-05-24 and follow-up of 2030-06-30, both in `evidence/CO-3.2.3/` |

## 1. Summary

We read the July filing, the STIG Manager export it cites, every checklist file it lists, and the POA&M items that carry the open rules. We also read the August rescan that closed POAM-2030-033.

| Finding | Severity | Decision | Date | Due |
|---|---|---|---|---|
| CRI-2030-014-F01 | CAT II | Closed on the results report, with no change | 2030-05-24 | None |
| CRI-2030-014-F02 | CAT II | Stays open, with a new due date | 2030-08-27 | 2030-09-30 |
| CRI-2030-014-F03 | CAT II | Retired with a note, unchanged, with one remark | 2030-06-30 | None |
| CRI-2030-014-F04 | CAT III | Retired with a note, unchanged, with one remark | 2030-06-30 | None |
| CRI-2030-014-F05 | CAT III | Retired, and the date remark is resolved | 2030-06-30 | None |

The overall result stays Marginal. F02 is still the finding that holds it there.

## 2. CRI-2030-014-F02: STIG and ACAS Results

**Decision.** The finding stays open. The program met two of the four closure conditions, but the evidence for the other two is thin and partly contradicted. The new due date is 2030-09-30.

**What the program met.**

1. The four deviation CAT I rules are on the POA&M. POAM-2030-035 holds RHEL-09-231190, and POAM-2030-036 holds RHEL-09-215105, RHEL-09-255065, and RHEL-09-255075 (`tools/poam/poam.yaml`). Neither rule set yet has the government AO's acceptance in `tools/risk/acceptances.yaml`, which those items track to 2030-09-30.
2. Every open CAT I and CAT II count in the export maps to POAM-2030-033 to POAM-2030-036. POAM-2030-033 closed on 2030-08-24 on a rescan of all 33 RHEL 9 hosts (`evidence/DI-5.4.1/rhel-ssh-client-rescan-2030-08.md`). We read its export and the two new full checklists, and both rules now read not a finding.

**Why it stays open.** We found four gaps.

1. **The export gives counts, not rule results.** `evidence/DI-5.4.1/stig-manager-export-2030-07.csv` holds one row for each of 63 assets. Each row gives a rule total and a tally by status. It names no rule and no rule status, so we cannot sample any asset against its STIG from it.
2. **The checklists contradict the export.** The export reports every Windows server with 273 rules and none unreviewed. Yet the July checklists for `dc-ca-02`, `dc-vault-01`, and `alt-vault-01` hold 10 rows each, with one row reading "The STIG's other requirements" marked not reviewed. The same holds for `dc-kc-01` and `alt-kc-01` (`evidence/DI-3.3.3/`), and for `dc-ca-01`, which is still its June file. The APIC, StorageGRID, NIOS, and Palo Alto checklists are also still partial (`evidence/NE-1.2.1/`, `evidence/DI-3.3.3/dc-sg-admin-01-gpos-srg.cklb`). Only the two RHEL 9 key import hosts have full checklists.
3. **Two results are asserted, not filed.** The filing says ACAS audited the APIC with credentials on 2030-07-22, but no scan record is in the repository. It says the ISSM accepted the StorageGRID alternative in writing on 2030-07-26, but no signed acceptance is filed. That alternative reads the grid against its own checklist, which is one of the partial files above.
4. **Three Tier 0 workstations are missing.** `kpaw-dc-01`, `kpaw-dc-02`, and `kpaw-alt-01` are built hosts in `infra/ansible/inventories/datacenter/hosts.yml`, and `infra/vpmp/directives.yaml` tracks patches to them. The export and the filing do not list them, and neither states why.

**A record to correct.** POAM-2030-023 closed on 2030-07-31, before we decided on the evidence it sent. The program should reopen that item, or open a successor, so the POA&M carries the finding while it stays open. `tools/compliance/audits.yaml` still shows F02 open only to 2030-07-31.

**A point for the government AO.** Item 8 of the C11 addendum reads Met on the ground that every keys tier asset has its own checklist (`evidence/GV-5.7.3/c11-package-addendum.md`). Six of those eight checklists are partial in the same way. We state this fact for the AO and make no judgment on the addendum.

**What closes it by 2030-09-30.**

1. File a full checklist for each built asset, or a STIG Manager export that lists each rule and its status for each asset.
2. Replace each partial checklist named above, so no file the filing cites holds an unreviewed row.
3. File the APIC credentialed audit result and the ISSM's signed acceptance of the StorageGRID alternative.
4. Add the three privileged access workstations, or state in writing which coverage baseline holds their results and file those results.
5. Enter any further CAT I or CAT II result on the POA&M. POAM-2030-034, POAM-2030-035, and POAM-2030-036 may keep their own dates.

## 3. CRI-2030-014-F03: The Directive Register

**Decision.** The retirement of 2030-06-30 stands.

The register now holds 73 entries and is current through 2030-08-14 (`infra/vpmp/directives.yaml`). The July and August notices each carry a ticket, a report date, and a status. 2030-A-0008 met its compliance date of 2030-08-13 on 2030-07-28.

**Remark.** The program said Kendra Voss would compare each SEC key with the Service Desk export by 2030-07-31. The register header still says the repository holds no such export, and we found no record of that comparison. The program should file it or say it did not happen.

## 4. CRI-2030-014-F04: Four Evidence Gaps

**Decision.** The retirement of 2030-06-30 stands, since we checked the four controls against their records directly at that time.

**Remark.** The program said the ISSM would send the year-1-2029 completeness report output by 2030-07-31. We found no record that it was sent. We ran `tools/evidence/completeness.py year-1-2029` on 2030-08-27, and it still stops on cycle records with no closed cycle issue. Those include five June records, such as `evidence/RC-1.7.2/2030-06.md`. The SCA's branch run of 2030-07-14 completed (`evidence/CO-2.3.2/delivery-sca-2030-07.md`), but that run is not the program's own output. We do not reopen the finding on this point.

## 5. CRI-2030-014-F05: Two Pages and Their Records

**Decision.** Retired, unchanged. The date remark is resolved. CMP version 1.18 and CCB-2027-203 both date the correction 2030-05-28, and POAM-2030-025 now records that date with a correction (`evidence/CO-3.2.3/response-followup-cri-2030-014.md`).

## 6. What We Could Not Judge

Every checklist, export, scan count, and IAVM notice is marked Notional. We judged whether the records meet the closure conditions, not whether a live system would show the same results. We could not confirm the APIC scan or the StorageGRID read, since neither left a record. We did not judge whether the government AO will accept POAM-2030-035 and POAM-2030-036.

## 7. Next Steps

The program sends the F02 closure evidence to the team lead by 2030-09-30. We retire F02 on our own record only after we accept that evidence. The program records this decision against POAM-2030-023 through CO-3.2.3.

Lt Col Adaeze Brennan, inspection team lead (notional), 2030-08-27
