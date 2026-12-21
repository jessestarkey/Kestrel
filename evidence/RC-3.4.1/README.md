# RC-3.4.1: Alternate Processing/Work Site Designation and Agreement

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-12-13, on the demo clock |
| Story | [RC-3.4](https://github.com/jessestarkey/Kestrel/issues/1332) |
| Issue | [#1333](https://github.com/jessestarkey/Kestrel/issues/1333) |
| Performed by | Platform Team, with the parent organization's facility manager |
| Approved by | Configuration Control Board, [CCB-2027-156](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CP-2(2), CP-6, CP-6(1), CP-6(2), CP-6(3), CP-7, CP-7(1), CP-7(2), CP-7(3), CP-7(4) |

## What Was Done

The alternate site register records the site, its agreement, what is staged there, and what could still make it unreachable. The site is a parent organization facility 260 miles from the data center. The register judges separation by six failure domains rather than distance alone. Three are shared, namely one carrier, one meet-me point, and the directory forest, and each names what keeps it from taking both sites.

The parent organization's facility agreement was received as a Notional delivery. Only the program manager and the chief engineer may activate the site, which is the roster's fallback authority. The 4-hour services run there within 4 hours, and ten work seats are ready within 24 hours. KESTREL's access ranks ahead of the facility's non-essential tenants in an area-wide emergency.

Every 4-hour system in a data center segment has a standby at the site, so operations begin there rather than being arranged there. The standbys cover the directory and DNS, the PKI and the second nShield, the backup key manager, CyberArk, the firewall pair, and the backup repository. Break-glass credentials sealed in the site's safe work with the directory down. The CP's Section 6 now states each of these, and its accessibility table answers three events that could cut the site off.

Items to confirm on a live system:
- That each standby at the site is current and starts within the 4-hour window, in the first yearly failover exercise.

## Artifacts

| Artifact | Kind |
|---|---|
| [The alternate site register](https://github.com/jessestarkey/Kestrel/blob/main/tools/contingency/alternate-site.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/contingency/check_alternate.py), with its test | Real, in this repository |
| [CP, Section 6](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan#6-alternate-site-and-telecommunications-arrangements) | Real, in this repository |
| [The facility agreement delivery](delivery-facility-agreement.md) | Notional |

## How It Was Verified

- The check confirms the site is over 250 miles away, every failure domain is assessed, and each shared domain names its answer.
- It confirms only the roster's fallback authority may activate the site, within the stated windows, and that the agreement has its delivery record.
- It confirms every 4-hour data center system in the backup coverage baseline has a standby, and every staged system is in the baseline.
- Its test rejects 20 broken copies of the register and the CP page.
