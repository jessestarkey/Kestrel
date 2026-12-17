# NE-1.6.2: Security Level Target (SL-T) Assignment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING |
| Story | [NE-1.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Fleet Operations |
| Approved by | The Configuration Control Board, for the CMP's Section 8, in [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-7(21) (partial), SC-7(5) (partial) |

## What Was Done

Each zone takes the security level target its worst consequence sets, rather than a level chosen per zone. The model names four consequence classes. A compromise that could cost an aircraft, or one at the IT/OT boundary, sets level 3. A loss that stops one site's services or corrupts recordings sets level 2. The aircraft, station, and launch zones therefore target level 3, the site services and the reserved workstation zone target 2, and the IT/OT DMZ targets 3.

Each conduit targets at least the higher level of the zones it joins, so the conduits to the DMZ and between the station and the datalinks target 3. The levels follow IEC 62443-3-3's four definitions, from unintentional or accidental misuse at level 1 to sophisticated means with extensive resources and high motivation at level 4. The CMP's zone table states each target, and the check fails if the table and the model disagree.

## Artifacts

| Artifact | Kind |
|---|---|
| [`ot-zones.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-zones.yaml) | Real, in this repository |
| [The zone model check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_ot_zones.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_ot_zones.py) | Real, in this repository |
| [The CMP](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan), Section 8, Zones and conduits | Real, in this repository |
| The risk assessment behind each consequence class, under the Risk Management Program Charter | Notional |

## How It Was Verified

- The check confirms every zone's target is its consequence's, and every conduit's is at least that of each zone it joins.
- Its test rejects a zone below its consequence, a level IEC 62443 does not define, and a conduit below a zone it joins.
- The level wording follows IEC 62443-3-3's published definitions, read from the standard's public summary.
