# DI-5.4.1 July 2030 Filing: Full STIG Results for Each Built Asset, and the Two Scans Left Uncredentialed

> **Notional system.** KESTREL is fictional. This record shows what a filing of full checklist results and credentialed scan results for every built asset holds. The export, the counts, and every result in them are notional.

| Field | Value |
|---|---|
| Answers | POAM-2030-023, milestones 2, 3, and 4, due 2030-07-31, from CRI-2030-014-F02, and item 8 of the addendum under C11 |
| Filed | 2030-07-29, on the demo clock |
| Performed by | Priya Raman and Kendra Voss, ISSOs, with the Platform Team for each export |
| Reported to | Marcus Oyelaran, ISSM |
| Sent to | The inspection team lead (notional), on 2030-07-30 |
| Procedure | [CMP Section 4](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#4-hardening-baselines-and-frameworks) and [VPMP Section 2](https://github.com/jessestarkey/Kestrel/wiki/Vulnerability-and-Patch-Management-Plan) |
| Earlier filing | [June 2030, one asset for each class](stig-and-acas-2030-06.md) |

## The Export of Every Built Asset

The ISSOs loaded each STIG's full rule content into STIG Manager by release and reviewed every rule for every asset. STIG Manager's export of 2030-07-29, [`stig-manager-export-2030-07.csv`](stig-manager-export-2030-07.csv), lists each asset with its full rule results. No asset in the export holds a rule left unreviewed.

| Asset class | Assets | STIG or SRG | Open CAT I | Open CAT II |
|---|---|---|---|---|
| RHEL 9 servers | 33 | RHEL 9 STIG, V2R10 | 6 on each guest, 5 on each KVM host | 1 on each |
| Windows Server 2022 servers | 15 | Windows Server 2022 STIG | 0 | 1 on each |
| Palo Alto firewalls and Panorama | 7 | Palo Alto Networks NDM STIG, V3R3 | 0 | 0 |
| Infoblox NIOS appliances on premises | 4 | Infoblox NIOS 9.x STIG, V1R1 | 0 | 0 |
| ACI fabric | 1 APIC cluster | Cisco ACI NDM STIG, V1R2 | 0 | 0 |
| StorageGRID | 1 grid | General Purpose Operating System SRG | 0 | 0 |
| Backup key manager | 2 nodes | General Purpose Operating System SRG | 0 | 0 |

The 59 scanned hosts, the APIC cluster, and the grid are the ones the milestone names. The two KeyControl nodes are added because they sit in the flight safety and keys tier, though ACAS does not scan them.

## The Flight Safety and Keys Tier

Item 8 of the addendum asks for a current checklist for each built asset in that tier. Each now has its own checklist file, beside the export.

| Asset | Checklist |
|---|---|
| dc-rfs-01 | [`dc-rfs-01-rhel9-stig.cklb`](../../../DI-3/DI-3.1/DI-3.1.2/dc-rfs-01-rhel9-stig.cklb), filed 2030-06-27 |
| alt-rfs-01 | [`alt-rfs-01-rhel9-stig.cklb`](../../../DI-3/DI-3.1/DI-3.1.2/alt-rfs-01-rhel9-stig.cklb) |
| dc-ca-01 | [`dc-ca-01-windows-server-2022-stig.cklb`](../../../DI-3/DI-3.1/DI-3.1.2/dc-ca-01-windows-server-2022-stig.cklb), filed 2030-06-27 |
| dc-ca-02 | [`dc-ca-02-windows-server-2022-stig.cklb`](../../../DI-3/DI-3.1/DI-3.1.2/dc-ca-02-windows-server-2022-stig.cklb) |
| dc-vault-01 | [`dc-vault-01-windows-server-2022-stig.cklb`](../../../DI-3/DI-3.1/DI-3.1.2/dc-vault-01-windows-server-2022-stig.cklb) |
| alt-vault-01 | [`alt-vault-01-windows-server-2022-stig.cklb`](../../../DI-3/DI-3.1/DI-3.1.2/alt-vault-01-windows-server-2022-stig.cklb) |
| dc-kc-01 | [`dc-kc-01-gpos-srg.cklb`](../../../DI-3/DI-3.3/DI-3.3.3/dc-kc-01-gpos-srg.cklb) |
| alt-kc-01 | [`alt-kc-01-gpos-srg.cklb`](../../../DI-3/DI-3.3/DI-3.3.3/alt-kc-01-gpos-srg.cklb) |

The nShield HSMs in the same tier take no checklist. They are FIPS 140-3 validated modules that the coverage baseline excludes, and their audit records reach Splunk under DA-3.4.3.

## The Credentialed Scans

ACAS ran its weekly credentialed scan of every on-premises host and device on 2030-07-22. Each of the 59 hosts' scan records shows its local checks ran.

The APIC cluster now has a credentialed audit of its own. The Platform Team created a read-only APIC account on 2030-07-15, and its password sits in the KESTREL-Scanning safe with the other scan credentials. ACAS's ACI audit read the fabric's configuration through the APIC's REST API on 2030-07-22, with no High or Critical result.

StorageGRID still has no ACAS audit, since Tenable publishes none for it. The ISSM accepted a dated alternative in writing on 2030-07-26. The Grid Manager's configuration export is read against the grid's checklist each month, alongside the uncredentialed scan and NetApp's advisories under the VPMP. The first such read, on 2030-07-26, matched the grid's checklist.

## The Open CAT I and CAT II Results

Every open CAT I or CAT II result the full results show is already on the POA&M. The manual reviews found no open rule outside these four items.

| Result | Assets | POA&M item |
|---|---|---|
| RHEL-09-255064 and RHEL-09-255070, the SSH client lists, CAT I | All 33 RHEL 9 servers | POAM-2030-033 |
| RHEL-09-433016 and the Windows allow-listing row, CAT II | All 33 RHEL 9 servers and all 15 Windows Server 2022 servers | POAM-2030-034 |
| RHEL-09-231190, guest partitions unencrypted, CAT I | The 27 RHEL 9 guests | POAM-2030-035 |
| RHEL-09-215105, RHEL-09-255065, and RHEL-09-255075, CAT I | All 33 RHEL 9 servers | POAM-2030-036 |

The KVM hosts meet RHEL-09-231190, since each encrypts its own volumes under LUKS2. Each CAT III result stays with its owning team under CMP Section 4, since CRI-2030-014-F02 asks only for the CAT I and CAT II results on the POA&M.

## Result

Milestones 2, 3, and 4 of POAM-2030-023 are met by 2030-07-30. The ISSM sent this record's path to the inspection team lead on 2030-07-30. Whether it retires CRI-2030-014-F02 is the inspection team lead's decision.

## Correction of 2030-08-30

The inspection team lead kept CRI-2030-014-F02 open on 2030-08-27, and four statements above are inaccurate ([the team lead's closeout](../../../../CO/CO-3/CO-3.2/CO-3.2.3/delivery-closeout-cri-2030-014.md), Section 2). The record stays as filed, and each statement is corrected here.

| Statement above | What the records show |
|---|---|
| The export lists each asset with its full rule results, and no asset holds a rule left unreviewed | The export gives one row of counts for each of 63 assets. It names no rule and no rule status, so no asset can be sampled against its STIG from it |
| Each keys tier asset now has its own checklist file | Each has a file, but six of the eight are partial. The `dc-ca-02`, `dc-vault-01`, `alt-vault-01`, `dc-kc-01`, and `alt-kc-01` files hold about ten rows each, with one row reading "The STIG's other requirements" marked not reviewed, and `dc-ca-01` is still its June file. Only the two key import hosts have full checklists |
| The APIC has a credentialed audit of its own, run on 2030-07-22 | No scan record of that audit is in the repository |
| The ISSM accepted the StorageGRID alternative in writing on 2030-07-26 | No signed acceptance is filed, and the grid's own checklist, which the alternative reads against, is partial |

The filing also leaves out the three Tier 0 workstations `kpaw-dc-01`, `kpaw-dc-02`, and `kpaw-alt-01`. Each is a built host in the data center inventory, and the filing does not say why it is absent. The APIC, NIOS, and Palo Alto checklists in `evidence/NE/NE-1/NE-1.2/NE-1.2.1/` and the StorageGRID checklist are partial in the same way.

The government AO confirmed the same pattern in the `dc-vault-01` checklist and found item 8 of the addendum not met on 2030-08-30. POAM-2030-023 reopened on 2030-08-28, and its milestones 5 to 9 carry the team lead's five steps to 2030-09-30. Milestones 2 and 3 stay dated as filed, with a correction on each that the team lead did not accept them.
