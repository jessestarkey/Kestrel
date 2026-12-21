# DI-3.5.1: OT/ICS Vendor Hardening Guide Adoption

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-3.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Fleet Operations |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-2 (partial) |

## What Was Done

The OT baseline register now names the baseline for every connected OT device class. Each class that can be configured takes its manufacturer's hardening guide, with its title and revision, since a generic benchmark could disable a function a flight depends on. The ground control stations also take the DISA Windows STIG, with the manufacturer's conflicts recorded as deviations. They also run application allow-listing and anti-malware from the manufacturer's guide.

The ground segment switches and firewall are held by the network device baselines, which the register names. The manufacturer delivered the guides, the STIG conflict list, and the allow-listing policy, filed beside this record. CMP Section 4 now states the fleet baselines, and Fleet Operations proves each on the spare stations and the simulator in Phase 2.

Items to confirm on a live system:
- Each guide applied to its bench device, and the station's STIG checklist with its deviations, reviewed in STIG Manager.

## Artifacts

| Artifact | Kind |
|---|---|
| [The OT baseline register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-baselines.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_ot_baselines.py), with its test | Real, in this repository |
| [The CMP, Section 4](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#4-hardening-baselines-and-frameworks), fleet | Real, in this repository |
| [The manufacturer's delivery](delivery-hardening-guides.md) | Notional |
| The bench devices built to each guide | Notional, would exist in a live system |

## How It Was Verified

- The OT baseline check confirms every connected OT device class has one entry of a known kind, and every guide names its title, revision, and where it is applied.
- It confirms the station takes the STIG with its conflicts, allow-listing, and anti-malware, and each network class names a network device baseline.
- Its test rejects 15 broken registers, among them a guide with no revision and a station without allow-listing.
