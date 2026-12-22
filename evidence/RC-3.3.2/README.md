# RC-3.3.2: CP Tabletop Exercise Facilitation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-12-31, on the demo clock |
| Story | [RC-3.3](https://github.com/jessestarkey/Kestrel/issues/1328) |
| Issue | [#1330](https://github.com/jessestarkey/Kestrel/issues/1330) |
| Performed by | Platform Team, facilitated by the ISSM |
| Approved by | Configuration Control Board, [CCB-2027-159](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CP-4 (partial) |

## What Was Done

The first contingency plan tabletop was held and recorded, and its record is Notional. The ISSM facilitated, since the ISSM holds no contingency role and so never decides as well. The program manager, the chief engineer, both Tier 0 administrators, the recovery coordinator, an ISSO for the IRP handoff, the CSSP, Fleet Operations, and the facility manager took part.

The scenario was ransomware on the data center's virtualization hosts at night with an aircraft airborne, contained by isolating the data center. Four injects tested activation authority, recovery order, and handoffs. The group reached two decisions. The chief engineer activated the alternate site as backup authority, and Fleet Operations moved the airborne aircraft's station to station-only operation.

The group could not reach five decisions, and each became a finding. They concern starting a standby that may hold the adversary's changes, notifying a partner without the program manager, and the CSSP's monitoring order. The other two are an out-of-date printed call tree and the Arizona prerequisites. The next two tabletops close by 2029-06-30 and 2029-12-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The exercise register](https://github.com/jessestarkey/Kestrel/blob/main/tools/contingency/exercises.yaml), tabletop record TT-2028-H2 | Real, in this repository, with a Notional scenario and attendance |
| [CP Section 5](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan#5-restoration-testing-and-manualdegraded-mode-fallback), tabletops | Real, in this repository |

## How It Was Verified

- The check confirms the tabletop runs every half year, tests activation authority, recovery order, and handoffs, and is facilitated from outside the contingency roster.
- It confirms the record carries its Notional scenario and injects, and every finding it names is logged.
