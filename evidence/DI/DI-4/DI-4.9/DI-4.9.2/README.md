# DI-4.9.2: Virtual Patching

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-05-22, on the demo clock |
| Story | [DI-4.9](https://github.com/jessestarkey/Kestrel/issues/272) |
| Issue | [#274](https://github.com/jessestarkey/Kestrel/issues/274) |
| Performed by | Fleet Operations, with the Platform Team and the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-183](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-7 (partial) |

## What Was Done

The ground segment root now builds a virtual patching rule set from the unpatchable asset register. It resets every Threat Prevention match from low to critical, where the fleet's own rule sets leave low matches to the vendor's default. Each flaw the vendor reported is pinned by its threat IDs, which reset both ends whatever the signature's default action. Only the rules touching an unpatchable asset's zone take the group, which today means the disabled C4 and C6 rules.

The root also installs applications and threats content on every ground segment firewall, on the hubs' hourly schedule and threshold. Before this, the ground segment template set no content schedule, so a virtual patch would never have taken a new signature. The license register now counts the ground segment firewalls under the Threat Prevention contract.

Items to confirm on a live system:
- That the ground segment firewalls carry the Threat Prevention subscription the license register now records.
- That a threat exception for a pinned threat ID takes reset-both on the PAN-OS release the device group holds.

## Artifacts

| Artifact | Kind |
|---|---|
| [The ground-segment root](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ground-segment/main.tf), with its tests | Real, in this repository |
| [The unpatchable asset register](https://github.com/jessestarkey/Kestrel/blob/main/infra/vpmp/unpatchable.yaml) | Real, in this repository |
| [The license register](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/licenses.yaml), contract C08 | Real, in this repository |
| [The workstation flaws delivery](https://github.com/jessestarkey/Kestrel/blob/main/evidence/DI/DI-4/DI-4.9/DI-4.9.2/delivery-workstation-flaws.md) | Notional, a record of an outside delivery |

## How It Was Verified

- The root's tests confirm only the rules touching an unpatchable asset's zone take the group, that low matches are reset, and that every pinned threat ID resets both ends.
- They confirm every ground segment firewall installs new threat content.
- The check confirms the rule set blocks every severity from low up and that each flaw names a threat ID from a filed source.
