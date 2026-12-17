# DE-3.4.1: Windows Time Sync

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-06-03, on the demo clock |
| Story | [DE-3.4](https://github.com/jessestarkey/Kestrel/issues/1193) |
| Issue | [#1194](https://github.com/jessestarkey/Kestrel/issues/1194) |
| Performed by | Platform Team (Tier 0 administrators) |
| Approved by | Configuration Control Board, [CCB-2027-109](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-45 (full), SC-45(1) (full) |

## What Was Done

The Windows estate now takes time from the domain hierarchy, rooted in KESTREL's own time servers. The domain controller holding the PDC emulator role takes time from both servers in NTP client mode, and announces itself as a reliable source. Every other Windows host, the other domain controllers included, follows the domain hierarchy (NT5DS), as the Windows Server 2022 STIG's WN22-00-000440 requires. No Windows host takes time from a hypervisor's time provider.

The new time_sync role sets these values from the time register, so a host cannot differ from it. The register names the PDC emulator so the check can test it, and the role stops before changing anything if the role holder has moved. The servers themselves compare against DoD's authoritative time service, recorded in [the delivery record](delivery-dod-time.md).

Items to confirm on a live system:
- The flag for the PDC emulator's peers. Microsoft's settings reference uses 0x8, client mode, while its authoritative time server article appends 0x1. KESTREL uses 0x8, and the first run confirms `w32tm /query /status` shows a server as the source.
- That no member has a manual override, from `w32tm /query /configuration` on each host in the first run.

## Artifacts

| Artifact | Kind |
|---|---|
| [The time register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/time.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_time.py) and its test | Real, in this repository |
| [The time_sync role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/time_sync), [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/set-time-sync.yml), and [its settings test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/time-sync-settings.yml) | Real, in this repository |
| [CMP, Section 15](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#15-audit-and-accountability-procedures) | Real, in this repository |
| [The DoD time service delivery record](delivery-dod-time.md) | Notional |
| Each Windows host's `w32tm` output from the first run | Notional, would exist in a live system |

## How It Was Verified

- The time check confirms the PDC emulator is a domain controller in the inventory, takes time in NTP client mode, and that every other Windows host follows the domain hierarchy with no hypervisor provider.
- Its test rejects a PDC emulator that is not a domain controller, members taking time by NTP, a hypervisor provider in use, and a group missing from the inventory.
- The settings test confirms the PDC emulator's peer list and that the playbook covers every group the register names.
- Microsoft Learn's Windows Time settings reference and authoritative time server article were read for the registry values, and the STIG rule text on stigviewer.com.
