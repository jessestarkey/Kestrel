# NE-1.2.2: Device Management Plane Hardening

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-27, on the demo clock |
| Story | [NE-1.2](https://github.com/jessestarkey/Kestrel/issues/328) |
| Issue | [#330](https://github.com/jessestarkey/Kestrel/issues/330) |
| Performed by | Platform Team (Tier 0 administrators, Owen Pritchard), with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-097](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-6 (partial) |

## What Was Done

Every network device's management plane now follows one set of rules in the baseline register, and the two roots that configure devices read those rules from it. The rules follow the Palo Alto and Cisco ACI NDM STIGs:
1. Administrators sign in with Active Directory accounts held in CyberArk's KESTREL-Network safe, checked against two domain controllers over LDAPS with the certificate verified.
2. Each device keeps one local account of last resort, usable only at the console.
3. Management interfaces accept only the PSM session hosts' subnets inside each site's Tier 0 segment, over HTTPS or SSH.
4. Telnet, HTTP, and SNMP are off. KESTREL runs no SNMP manager, and a device that later needs SNMP takes version 3 with authentication and privacy.
5. A session ends after 10 idle minutes, and three failed sign-ins lock the account for 15 minutes.

The Panorama root now builds an LDAP profile and an authentication profile with that lockout in the hubs' template. The ACI root builds the APIC's LDAP providers, its login domain, directory sign-in with local sign-in only at the console, and the idle timeout and lockout. Each bind password reaches the pipeline from CyberArk.

The data center fabric reaches the hub firewall over static routes, so no interior routing adjacency exists to authenticate. The circuits' BGP sessions are already authenticated in the circuit design.

Even so, four PAN-OS settings have no resource in the Panorama provider: the management interface's permitted addresses, its service settings, the idle timeout, and IPv6 firewalling. The register lists them, and the Platform Team sets them in the template under a change record. Each firewall's STIG review confirms them, which leaves them outside the pipeline's drift comparison. The Infoblox Grid's settings are in the same position. Only its banner is set by code, through the `nios_banner` role.

Items to confirm on a live system:
- The PAN-OS template settings above, on each firewall's first STIG review.
- The APIC's units for the lockout window and block duration, and that LDAPS sign-in succeeds with the provider group the root creates.
- That the L3Out between the fabric and the data center hub uses static routes, as the register records.

## Artifacts

| Artifact | Kind |
|---|---|
| [The device baseline register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/device-baselines.yaml), `management_plane`, with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_device_baselines.py) and its test | Real, in this repository |
| [The Panorama root](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/panorama/main.tf) and [the ACI root](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/aci/main.tf), each with OpenTofu tests | Real, in this repository |
| The template change record for the settings the provider cannot set | Notional |

## How It Was Verified

- Both roots' OpenTofu tests confirm two LDAPS directory servers, lockout after three failures, and, on the APIC, local sign-in only at the console and a 10 minute idle timeout.
- The check rejects one directory server, plain LDAP, an unverified certificate, an admin source outside Tier 0, Telnet left on, SNMP below version 3, a longer timeout, and a weaker lockout.
- The idle timeout, lockout, single local account, and central authentication requirements were read from the Palo Alto NDM STIG V3R3, rules V-228658, V-228660, V-268323, and V-228673. The resource names and attributes were checked against the PAN-OS 2.0.15 and ACI 2.x provider schemas.
