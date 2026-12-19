# DI-5.3.3: Host Firewalls

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-5.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-7(12) (partial) |

## What Was Done

Every server and privileged access workstation now denies inbound connections by default and opens only the ports its asset type offers. A new host_firewall role does this on both operating systems. On Windows it confirms every profile blocks inbound, as the Firewall STIG sets, and adds one allow rule per port. On RHEL it makes the firewalld drop zone the default and opens each port there. The host protection register maps each inventory group to its asset type and ports, and a host takes the ports of every group of its own system.

Building the map showed that the service restriction policy was missing ports its hosts serve. The domain controllers lacked NTP, WinRM, and RDP, the Windows servers lacked the vaults' protocol, the backup service, and certificate enrollment, and the RHEL servers lacked PostgreSQL and the Veeam data mover. The privileged access workstations claimed no inbound service, though Ansible reaches them over WinRM. Each service is now in its asset type, named for the hosts that offer it, and the check fails any group that opens a port its asset type does not list. The CMP's Section 6 now holds the host firewall baseline.

The daily verification fails any host whose firewall is off or no longer denies by default.

Items to confirm on a live system:
- Each host's listening ports against its groups' ports, on the first verification run, starting with the Veeam and CyberArk servers.
- That no Windows host loses Ansible or Configuration Manager reach after the rules apply.

## Artifacts

| Artifact | Kind |
|---|---|
| [The host_firewall role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/host_firewall) and [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/set-host-firewall.yml) | Real, in this repository |
| [The host protection register's firewall map](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/host-protection.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/check_host_protection.py), with its test | Real, in this repository |
| [The service restriction policy's added services](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/service-restriction.yaml) | Real, in this repository |
| [CMP, Section 6](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#6-service-restriction-and-least-functionality) | Real, in this repository |
| Each host's firewall after the first run | Notional, would exist in a live system |

## How It Was Verified

- The host protection check fails if a group opens a port its asset type does not offer, names an asset type or inventory group that does not exist, or if an agentable host is in no firewall group of its own system or outside the playbook.
- Its test proves each of those and a default zone that allows inbound. The settings playbook test computes the ports for a Splunk indexer, an issuing authority, and a workstation.
