# DI-4.1.2: Unified Endpoint Management

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-25, on the demo clock |
| Story | [DI-4.1](https://github.com/jessestarkey/Kestrel/issues/1612) |
| Issue | [#1614](https://github.com/jessestarkey/Kestrel/issues/1614) |
| Performed by | The Tier 0 administrators, with the Platform Team |
| Approved by | Configuration Control Board, through CMP version 0.21 and CCB-2027-082 |
| Controls supported | CM-6(1) (partial), AC-19 (partial) |

## What Was Done

Configuration Manager's site server joined the Tier 0 enclave's inventory and its Tier 0 endpoint class. Like the other Tier 0 hosts, it gets the Defender for Endpoint sensor, file integrity monitoring, and the Tier 0 scanner. Co-management moves only the compliance workload to Intune, so Intune reports each workstation's compliance state to Entra ID, which the privileged Conditional Access filter requires.

The privileged filters already required a compliant device, but nothing set that state, so no administrator could have signed in. CCB-2027-082 approved co-management and added Intune to DI-4.1's selection in SIP version 0.26. Microsoft documents co-management with a DoD tenant only in its non-English service description, so the first workstation is a pilot that confirms enrollment and compliance reporting before the rest move. The VDI session hosts enroll in Intune at Entra join, which the host pool code sets when it is written.

## Artifacts

| Artifact | Kind |
|---|---|
| [The device compliance register](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/device-compliance.yaml) | Real, in this repository |
| [The site server in the inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/inventories/datacenter/hosts.yml) and [the endpoint coverage baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/coverage.yaml) | Real, in this repository |
| [CCB-2027-082](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) and SIP version 0.26 | Real, in this repository |
| The co-management setting in the Configuration Manager console, and the pilot's result | Notional, would exist in a live system |

## How It Was Verified

- [The device compliance check](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/check_device_compliance.py) fails if the site server leaves the inventory or its Tier 0 class. It also fails if a device class's group stops covering the devices its privileged filter allows, or if planned enrollment says nothing about what remains.
- The endpoint coverage check confirms the site server is onboarded and watched like the other Tier 0 hosts. The quarterly configuration review confirms the console's co-management setting against the register.
