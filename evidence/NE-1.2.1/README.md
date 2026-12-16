# NE-1.2.1: Network Device Hardening Baseline Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-27, on the demo clock |
| Story | [NE-1.2](https://github.com/jessestarkey/Kestrel/issues/328) |
| Issue | [#329](https://github.com/jessestarkey/Kestrel/issues/329) |
| Performed by | Platform Team, with the Security Team (ISSO, Tomás Herrera) |
| Approved by | Configuration Control Board, [CCB-2027-097](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-6 (partial) |

## What Was Done

The Platform Team wrote down a hardening baseline for each class of network device, in a register a check tests. It extends the DISA STIG basis that Configuration Frameworks already adopted for servers to the firewalls, Panorama, the fabric, and the resolvers. Each class names its STIGs with the release adopted, how compliance is checked, its phase, and its approved deviations:
- **Palo Alto firewalls:** the Palo Alto Networks NDM STIG V3R3, ALG STIG V3R4, and IDPS STIG V3R2.
- **Panorama:** DISA publishes no Panorama STIG, so the NDM STIG's management requirements apply to it.
- **ACI fabric:** the Cisco ACI NDM, Layer 2 Switch, and Router STIGs, each V1R2. The NDM STIG carries the APIC's own rules.
- **Infoblox NIOS:** the Infoblox NIOS 9.x STIG V1R1 and the Infoblox 8.x DNS STIG V1R4.
- **Ground segment switches, from Phase 2:** the manufacturer's guide, with the Layer 2 Switch SRG where it does not conflict.

The cloud provider hardens the network beneath the hub, the ExpressRoute gateways, and Application Gateway, which KESTREL inherits.

Building the register corrected two claims. The SIP and the SSP said the SCAP Compliance Checker checks the ACI fabric. DISA's content for these products is a manual-review benchmark, so each device is now reviewed by hand in STIG Manager. The SIP no longer lists the SCAP Compliance Checker for this outcome. No class has an approved deviation yet.

Items to confirm on a live system:
- Each STIG release against DISA's library at approval. The releases came from a mirror of the library, because DISA's own download page could not be read.
- Whether DISA ships SCAP content for any of these products. If it does, the matching class moves to automated scans.

## Artifacts

| Artifact | Kind |
|---|---|
| [The device baseline register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/device-baselines.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_device_baselines.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_device_baselines.py) | Real, in this repository |
| Each device's first checklist in STIG Manager | Notional |

## How It Was Verified

- The check fails on a class without a dated STIG release, a deviation without a board decision or past its expiry, or a configuring root that belongs to no class. Its test proves 16 broken registers are rejected.
- The STIG titles, releases, and dates were read from STIG Viewer's copy of the DISA STIG library.
