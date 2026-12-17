# NE-1.6.1: Zone and Conduit Model Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING |
| Story | [NE-1.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Fleet Operations, with the Platform Team for the IT/OT DMZ |
| Approved by | The Configuration Control Board, for the CMP's Section 8, in [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-7 (partial), SC-7(21) (partial) |

## What Was Done

The ground segment's zones and conduits are now one model, in `ot-zones.yaml`, under IEC 62443-3-2. Each of the two Notional operating sites has five zones: the aircraft and datalinks, the ground control stations, launch and recovery, the operating site services, and the reserved payload processing workstation. Six conduits join them, and each conduit lists the rules it permits, the zones each rule joins, the applications it carries, and the system description flows it serves.

The model drives the rest of the network records. The segment plan gains ten segments, one for each zone at each site, in the new 10.40.0.0/16 operating sites range. The IT/OT DMZ is split into four components, so every session between IT and OT ends on a staging server, a relay, a jump host, or the ground segment Panorama. The CMP's Section 8 now describes the model, its six conduits, and the DMZ, and no longer defers them to Phase 3.

The check fails when the model and its sources drift apart. It holds the segment plan, the rule base, the system description's flows, the transfer paths, and the PPSM baseline to the model on every change.

## Artifacts

| Artifact | Kind |
|---|---|
| [`ot-zones.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-zones.yaml) | Real, in this repository |
| [The zone model check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_ot_zones.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_ot_zones.py) | Real, in this repository |
| [`segments.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/segments.yaml), the ten operating site segments | Real, in this repository |
| [`hybrid-connectivity.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/hybrid-connectivity.yaml), the operating sites range | Real, in this repository |
| [The CMP](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan), Section 8, Zones and conduits | Real, in this repository |
| [The system description](https://github.com/jessestarkey/Kestrel/blob/main/docs/01-system-description.md), the IT/OT DMZ and ground segment network rows | Real, in this repository |
| Each site's zones as cabled and addressed | Notional |

## How It Was Verified

- `python infra/network/check_ot_zones.py` passes on 5 zones at 2 sites, 6 conduits with 10 rules, and 4 DMZ components behind 3 hub rules.
- Its test rejects 21 broken models, among them a zone moved off its segment, two sites that overlap, and a flow the system description lacks.
- `check_segments.py` and `infra/network/check.py` pass with the new segments and range.
