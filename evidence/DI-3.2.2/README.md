# DI-3.2.2: Virtual Machine Golden Images

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-08-26, on the demo clock |
| Story | [DI-3.2](https://github.com/jessestarkey/Kestrel/issues/226) |
| Issue | [#228](https://github.com/jessestarkey/Kestrel/issues/228) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | CM-2 (partial), CM-7 (partial) |

## What Was Done

Packer builds one golden image per approved server operating system, RHEL 9 and Windows Server 2022, on the data center's image build host. Each starts from the vendor's media, mirrored in Artifactory with its checksum, and takes the same STIG role as a running server. The images then shed services no server runs, and the Windows image removes its build account and WinRM listener on each new server's first boot.

Every server at the data center, the alternate site, and the IT/OT DMZ runs on KVM hosts on Red Hat Enterprise Linux, provisioned from these images. KVM became the on-premises hypervisor in decision CCB-2027-015, since the SIP's catalog named none. KESTREL runs no server images of its own in the cloud.

In the cloud, every virtual machine runs on Azure Dedicated Hosts its own subscription holds, as Microsoft's IL5 guidance requires in the US Gov regions. The hub's firewall pair moved from an isolated VM size to a dedicated host in each zone.

## Artifacts

| Artifact | Kind |
|---|---|
| [The server image template](https://github.com/jessestarkey/Kestrel/blob/main/infra/images/servers.pkr.hcl) and [the build job](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/build-images.yml) | Real, in this repository |
| [The RHEL 9 image playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/image-rhel9.yml), [the Windows Server image playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/image-windows-server.yml), and [the Windows STIG role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/stig_windows) | Real, in this repository |
| [The dedicated host module](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/modules/dedicated-hosts) and [the cloud hub](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/hub) | Real, in this repository |
| [The compute baseline check](https://github.com/jessestarkey/Kestrel/blob/main/infra/images/check.py) and [its test of broken baselines](https://github.com/jessestarkey/Kestrel/blob/main/infra/images/test_check.py) | Real, in this repository |
| [CMP, Section 4, Hardening Baselines and Frameworks](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#4-hardening-baselines-and-frameworks) | Real, in this repository |
| [Decision CCB-2027-015](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The first image build's log, its checksums, and each image's SCAP Compliance Checker results in STIG Manager | Notional, would exist in a live system |

## How It Was Verified

- Packer validates the template, with the hardening playbooks, in the Server images job.
- The dedicated host module's tests refuse an unapproved host SKU, a zonal group with several fault domains, and a group missing a host for a fault domain. The hub's tests confirm each firewall runs on a dedicated host in its zone.
- The compute check confirms every virtual machine is on dedicated hosts, every VM size matches its hosts' family, and each server image is built on premises and hardened by its STIG role. Its test rejects 16 broken baselines. They run in the Validate infrastructure workflow.
