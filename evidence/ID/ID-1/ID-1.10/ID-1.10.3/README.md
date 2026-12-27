# ID-1.10.3: Physical-Logical Access Correlation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [ID-1.10](https://github.com/jessestarkey/Kestrel/issues/49) |
| Issue | [#52](https://github.com/jessestarkey/Kestrel/issues/52) |
| Performed by | Security Team, with the PSO and Fleet Operations |
| Approved by | Configuration Control Board, [CCB-2027-174](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-6(6) |

## What Was Done

Splunk now compares sign-ins at consoles inside controlled areas with the person's badge-ins. The PSO's head end posts each badge transaction at a KESTREL area to the HTTP Event Collector, through a new badge-events source. A nightly report maps each account to its DoD ID number from the directory.

Two detections act on a mismatch. A ground control station sign-in with no granted badge-in to that site's station room in 12 hours alerts the shift lead and the Security Team. A sign-in at a data center privileged access workstation with no badge-in to the Tier 0 room raises a critical finding. A station checks its sign-ins locally, so a mismatch alerts and never denies.

The new source adds a few thousand records a day, which rounds to 0 GB, so daily volume stays at 480 GB. The alternate site's facility sends no badge events, so its workstation is not compared, and the register records why.

Items to confirm on a live system:
- That the head end's records carry KESTREL's area IDs and UTC times, against its first transactions.
- That the stations' sign-in records name the account in a form the DoD ID lookup resolves.

## Artifacts

| Artifact | Kind |
|---|---|
| [The physical access register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/pacs.yaml), correlation section | Real, in this repository |
| [The badge-events source](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml), [the DoD ID report](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/reports/physical-access.yaml), and [the correlation detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/physical-logical.yaml) | Real, in this repository |
| [The PSO's badge event delivery](https://github.com/jessestarkey/Kestrel/blob/main/evidence/ID/ID-1/ID-1.10/ID-1.10.3/delivery-pso-badge-events.md) | Notional, a record of an outside delivery |
| [AMP Section 7](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#7-session-and-risk-based-access), decision table | Real, in this repository |

## How It Was Verified

- The check confirms the source carries the badge sourcetype with the DoD ID number, site, area, direction, and result, and that a report writes the DoD ID lookup.
- It confirms each console's detection reads both and names its areas, and that every site with areas is correlated or says why not.
- The Splunk checks confirm the source's index, parsing, timestamps, and volume within the license.
