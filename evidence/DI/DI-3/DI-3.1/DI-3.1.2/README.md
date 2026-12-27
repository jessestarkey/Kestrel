# DI-3.1.2: Configuration Frameworks

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-02-15, on the demo clock |
| Story | [DI-3.1](https://github.com/jessestarkey/Kestrel/issues/220) |
| Issue | [#222](https://github.com/jessestarkey/Kestrel/issues/222) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, through the CMP |
| Controls supported | CM-2 (partial) |

## What Was Done

DISA STIGs and SRGs are KESTREL's hardening basis, with the Cloud Computing SRG's IL5 requirements in the cloud, and the CMP records the choice and its tailoring.

On premises, the RHEL 9 STIG is applied through the SCAP Security Guide's STIG profile with OpenSCAP. Each approved deviation is listed in the role's variables and rendered as an XCCDF tailoring file. A deviation that is not listed cannot quietly exist on a host. None has been approved yet. In the cloud, the IL5 secure configuration initiative carries the requirements that Azure Policy can enforce.

## Artifacts

| Artifact | Kind |
|---|---|
| [CMP, Section 4, Frameworks](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#4-hardening-baselines-and-frameworks) | Real, in this repository |
| [The RHEL 9 STIG role, `infra/ansible/roles/stig_rhel9`](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/stig_rhel9) | Real, in this repository |
| [The IL5 secure configuration initiative](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/initiatives/kestrel-il5-secure-configuration.json) | Real, in this repository |
| [STIG report](https://jessestarkey.github.io/Kestrel/evidence/DI/DI-3/DI-3.1/DI-3.1.2/stig-rhel9-report.html) and [ARF results](https://github.com/jessestarkey/Kestrel/blob/main/evidence/DI/DI-3/DI-3.1/DI-3.1.2/stig-rhel9-arf.xml.gz) from a test run of the role, described below | Real, in this repository |
| [Decision CCB-2027-002](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| [The DISA checklist (CKLB)](https://github.com/jessestarkey/Kestrel/blob/main/evidence/DI/DI-3/DI-3.1/DI-3.1.2/dc-dns-01-rhel9-stig.cklb) exported from STIG Manager, with screenshots of the [collection](https://github.com/jessestarkey/Kestrel/blob/main/evidence/DI/DI-3/DI-3.1/DI-3.1.2/stig-manager-collection.png) and the [checklist](https://github.com/jessestarkey/Kestrel/blob/main/evidence/DI/DI-3/DI-3.1/DI-3.1.2/stig-manager-checklist.png) | Real, in this repository |
| [The importer, `tools/stig/stigman_import.py`](https://github.com/jessestarkey/Kestrel/blob/main/tools/stig/stigman_import.py) | Real, in this repository |
| ARF results from each data center server once it is built | Notional, would exist in a live system |

## How It Was Verified

- The role passes ansible-lint at its strictest profile in the Validate infrastructure workflow.
- The role ran end to end against a test host, as the results below show.

## Test Run Results

The role was run with its own playbook against a Rocky Linux 9 container, standing in for a RHEL 9 server. It used OpenSCAP 1.3.16 and the DISA STIG profile from the SCAP Security Guide 0.1.82. Every task succeeded, including writing the tailoring file and collecting the results.

A container is not a full host, so the STIG profile marked 402 rules not applicable, such as kernel, boot, partition, and audit rules. Of the rules that applied, 62 passed, and 6 failed and were fixed by the remediation in the role on this run. Two need a manual check, and one ended in an error.

Four still fail, and all four come from the test host rather than the role. The installed operating system is Rocky rather than RHEL, the container has no SSH server for the two SSH crypto policy rules, and Docker manages its name resolution. On a RHEL 9 server built from the data center image, the operating system rule passes and the role remediates the SSH settings. The program resolvers provide its name resolution. Each server is scanned the same way once it exists.

The results were then imported into STIG Manager 1.6.20, running locally in Docker, against the DISA RHEL 9 STIG, Version 2, Release 10. Every SCAP Security Guide rule cites the DISA vulnerability it implements, so all 433 decided checks mapped onto DISA rules. The checklist shows 67 not a finding, 4 open, and 362 not applicable to the container. The other 12 are left for an ISSO to review by hand, either because the scanner could not decide them or because the guide does not cover them.
