# DI-5.4.1 August 2030 Filing: Every RHEL 9 Host Rescanned After the SSH Client Lists Changed

> **Notional system.** KESTREL is fictional. This record shows what a filing of rescanned checklists after a baseline change holds. The export and every result in it are notional.

| Field | Value |
|---|---|
| Answers | POAM-2030-033, milestones 1 and 2, due 2030-07-31 and 2030-08-31 |
| Filed | 2030-08-20, on the demo clock |
| Performed by | Priya Raman and Kendra Voss, ISSOs, with the Platform Team for the scans |
| Reported to | Marcus Oyelaran, ISSM |
| Procedure | [CMP Section 2](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan) and [CMP Section 4](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#4-hardening-baselines-and-frameworks) |
| Earlier filing | [July 2030, every built asset](stig-and-acas-2030-07.md) |

## The Change

The KESTREL-CNSA crypto policy module had narrowed the cipher and MAC lists for both OpenSSH scopes. RHEL-09-255064 and RHEL-09-255070 check the client's back end against the FIPS lists exactly, so both failed on every RHEL 9 host. The board did not extend CCB-2027-098 to the client rules.

The Platform Team scoped the module's two lines to the OpenSSH server only, so the client keeps the FIPS lists the rules name. The role now also reads the client back end and fails a host whose lists differ. The board approved the change under CCB-2027-208, and the Tier 0 administrators applied it to every RHEL 9 host on 2030-07-28.

Every KESTREL server still offers its clients only the narrowed lists. A session between KESTREL hosts therefore negotiates AES-256 and SHA-512, as KMP Section 1 states.

## The Rescan

ACAS ran its SCAP audit with the RHEL 9 STIG benchmark on every RHEL 9 host on 2030-08-19. The ISSOs reviewed each result in STIG Manager on 2030-08-20.

| File | What it holds |
|---|---|
| [`stig-manager-export-rhel-2030-08.csv`](stig-manager-export-rhel-2030-08.csv) | All 33 RHEL 9 hosts, with both rules closed on each |
| [`dc-rfs-01-rhel9-stig-2030-08.cklb`](../../../DI-3/DI-3.1/DI-3.1.2/dc-rfs-01-rhel9-stig-2030-08.cklb) | The full checklist for the key import host in the Tier 0 segment |
| [`alt-rfs-01-rhel9-stig-2030-08.cklb`](../../../DI-3/DI-3.1/DI-3.1.2/alt-rfs-01-rhel9-stig-2030-08.cklb) | The full checklist for the key import host at the alternate site |

## Result

RHEL-09-255064 and RHEL-09-255070 now pass on all 33 RHEL 9 hosts. Milestone 1 was met on 2030-07-28 and milestone 2 on 2030-08-20. The other open CAT I and CAT II rules stay with POAM-2030-034, POAM-2030-035, and POAM-2030-036.
