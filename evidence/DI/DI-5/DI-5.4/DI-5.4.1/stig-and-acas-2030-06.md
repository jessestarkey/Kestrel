# DI-5.4.1 June 2030 Filing: STIG Checklists and Credentialed ACAS Results for Each Built Asset Class

> **Notional system.** KESTREL is fictional. This record shows what a filing of current STIG checklists and credentialed scan results holds. The checklists, the scan counts, and every result in them are notional.

| Field | Value |
|---|---|
| Answers | POAM-2030-023, milestone 2030-06-28, from CRI-2030-014-F02 |
| Filed | 2030-06-27, on the demo clock |
| Performed by | Priya Raman, Tomás Herrera, and Kendra Voss, ISSOs, with the Platform Team for each export |
| Reported to | Marcus Oyelaran, ISSM |
| Procedure | [CMP Section 4](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#4-hardening-baselines-and-frameworks) and [VPMP Section 2](https://github.com/jessestarkey/Kestrel/wiki/Vulnerability-and-Patch-Management-Plan) |

## What Was Filed

This record files one current checklist and one credentialed scan result for each built asset class. An asset class is built when its hosts or devices exist in the inventory or the device baselines with a phase already delivered. Each checklist names one asset that stands for its class, chosen from the flight safety and keys tier where the class has one there.

The checklists were exported from STIG Manager as CKLB files after the ISSOs accepted each review. Each sits in the evidence folder of the outcome that owns its hardening baseline, and the site's checklist viewer shows them all.

| Asset class | Asset | STIG or SRG | Checklist | Owning outcome |
|---|---|---|---|---|
| RHEL 9 servers | dc-rfs-01, the key import host | RHEL 9 STIG, Version 2, Release 10 | [`dc-rfs-01-rhel9-stig.cklb`](../../../DI-3/DI-3.1/DI-3.1.2/dc-rfs-01-rhel9-stig.cklb) | Configuration Frameworks |
| Windows Server 2022 servers | dc-ca-01, an issuing authority | Windows Server 2022 STIG | [`dc-ca-01-windows-server-2022-stig.cklb`](../../../DI-3/DI-3.1/DI-3.1.2/dc-ca-01-windows-server-2022-stig.cklb) | Configuration Frameworks |
| Palo Alto firewalls | vm-hub-fw-01 | Palo Alto Networks NDM STIG, V3R3 | [`vm-hub-fw-01-pa-ndm-stig.cklb`](../../../../NE/NE-1/NE-1.2/NE-1.2.1/vm-hub-fw-01-pa-ndm-stig.cklb) | Network Device Hardening Baseline Definition |
| Panorama | dc-panorama-01 | Palo Alto Networks NDM STIG, V3R3 | [`dc-panorama-01-pa-ndm-stig.cklb`](../../../../NE/NE-1/NE-1.2/NE-1.2.1/dc-panorama-01-pa-ndm-stig.cklb) | Network Device Hardening Baseline Definition |
| ACI fabric | dc-apic-01 | Cisco ACI NDM STIG, V1R2 | [`dc-apic-01-aci-ndm-stig.cklb`](../../../../NE/NE-1/NE-1.2/NE-1.2.1/dc-apic-01-aci-ndm-stig.cklb) | Network Device Hardening Baseline Definition |
| Infoblox NIOS | dc-nios-gm-01 | Infoblox NIOS 9.x STIG, V1R1 | [`dc-nios-gm-01-nios-stig.cklb`](../../../../NE/NE-1/NE-1.2/NE-1.2.1/dc-nios-gm-01-nios-stig.cklb) | Network Device Hardening Baseline Definition |
| Splunk Enterprise | dc-splunk-es-01 | Splunk Enterprise 8.x for Linux STIG | [`dc-splunk-es-01-splunk-stig.cklb`](../../../DI-3/DI-3.4/DI-3.4.2/dc-splunk-es-01-splunk-stig.cklb) | Secure Application Baselines |
| Third-party application servers | dc-pvwa-01, the CyberArk PVWA | Application Server SRG | [`dc-pvwa-01-app-server-srg.cklb`](../../../DI-3/DI-3.4/DI-3.4.2/dc-pvwa-01-app-server-srg.cklb) | Secure Application Baselines |
| Self-hosted PostgreSQL | dc-aapdb-01 | Crunchy Data PostgreSQL STIG | [`dc-aapdb-01-postgresql-stig.cklb`](../../../DI-3/DI-3.3/DI-3.3.4/dc-aapdb-01-postgresql-stig.cklb) | On-Premises Database Secure Baselines |
| StorageGRID | dc-sg-admin-01 | General Purpose Operating System SRG | [`dc-sg-admin-01-gpos-srg.cklb`](../../../DI-3/DI-3.3/DI-3.3.3/dc-sg-admin-01-gpos-srg.cklb) | On-Premises Storage Secure Baselines |

## How Each Checklist Was Built

The checklists take two forms, because the repository holds full rule content for only one STIG. First, the RHEL 9 checklist carries all 445 rules of the release the repository holds, with each rule's identifiers, text, and CCIs. The ACAS SCAP audit decided each automated rule, and Priya Raman reviewed the manual ones by hand.

Second, every other checklist lists the settings KESTREL's code configures for that class, one row per setting. A row cites a STIG identifier only where the repository already holds one, such as the four Remote Desktop rules and the four Palo Alto NDM rules. Each checklist's last row records that the STIG's other requirements await a manual review by the ISSO.

## The Credentialed Scan Results

ACAS ran its weekly credentialed scan of every on-premises host and device on 2030-06-24. The Tier 0 scanner, dc-acas-t0-01, scanned the Tier 0 hosts with the KESTREL-ScanTier0 credentials, and dc-acas-01 scanned the rest with the KESTREL-Scanning credentials. A result counts as credentialed only when the scan's own record shows the local checks ran.

| Asset class | Hosts scanned | Credentialed | Critical | High | Medium | Low |
|---|---|---|---|---|---|---|
| RHEL 9 servers | 33 | 33 | 0 | 0 | 3 | 6 |
| Windows Server 2022 servers | 15 | 15 | 0 | 1 | 2 | 4 |
| Palo Alto firewalls and Panorama | 7 | 7 | 0 | 0 | 1 | 0 |
| Infoblox NIOS appliances on premises | 4 | 4 | 0 | 0 | 0 | 1 |
| ACI fabric | 1 APIC cluster | No | 0 | 0 | 0 | 2 |
| StorageGRID | 1 grid | No | 0 | 0 | 0 | 2 |

The Splunk, application server, and PostgreSQL classes run on RHEL 9 or Windows Server hosts, so their results sit in those rows. The one High result is the June Windows cumulative update, which directive 2030-A-0006 carries to its compliance date of 2030-07-16. Every other result falls inside its VPMP tier deadline.

## What Stays Open

Two limits remain, and both are recorded rather than closed. First, ACAS holds no credentialed audit for the APIC cluster or the StorageGRID nodes, so their scans ran without credentials. Their configuration rests on the manual checklist reviews above until a credentialed audit exists.

Second, each checklist other than RHEL 9 covers only the settings KESTREL's code configures. The rest of each STIG awaits a manual review against its full rule content, which the ISSOs load into STIG Manager by release.

The open CAT I and CAT II results go on the POA&M under milestone 2030-07-31.

| Checklist | Rule or setting | Category | Disposition |
|---|---|---|---|
| RHEL 9 | RHEL-09-255064 and RHEL-09-255070, the SSH client lists | CAT I | No deviation covers them, since CCB-2027-098 names only the server rules |
| RHEL 9 | RHEL-09-433016, fapolicyd deny-all | CAT II | fapolicyd runs permissive, as the execution control register still sets audit mode |
| Windows Server 2022 | Application allow-listing | CAT II, the program's rating | App Control for Business runs in audit mode for the same reason |
| RHEL 9 | RHEL-09-231190, RHEL-09-255065, RHEL-09-255075, and RHEL-09-215105 | CAT I | Each is open under an approved deviation, CCB-2027-018 or CCB-2027-098 |
