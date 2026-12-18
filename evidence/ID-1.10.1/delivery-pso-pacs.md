# Delivery: Roster Import into the PSO's Physical Access Control Systems

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery would plausibly contain, so the activities that waited on it can be built.

| Field | Value |
|---|---|
| Parties | The PSO, for the physical access control systems at the mission data center and both operating sites |
| Delivered | A memorandum from the PSO accepting KESTREL's daily physical access roster as the source of badge authorizations for KESTREL's areas at those three sites (notional) |
| Delivery date | DATE-PENDING |
| Received by | Security Team, with IT Operations |
| Decision log | [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |

## What the PSO Delivered

The PSO agreed to four terms for the data center and the two operating sites.

- **Source of authority.** A badge reaches a KESTREL area only while the person's row in that site's roster names the area. The PSO grants no KESTREL area outside the roster, except escorted visits under its own visitor rules.
- **Import.** The badge office reads the day's roster from the Physical Access Roster request, checks its SHA-384 hash against the one on the request, and imports it each business day.
- **Matching.** The badge office registers each CAC through its PIV authentication certificate and links it to the roster row by the DoD ID number. A row with no registered card waits until the person brings the card in.
- **Removal.** A person absent from the roster loses every KESTREL area at the import, and the PSO records the removal in its own system.

## What It Allows KESTREL to Build

- PACS-to-Identity Platform Integration, whose roster now drives badge authorizations at these sites.

## Limits and Open Terms

- The import runs each business day, so a removal can wait up to three days over a weekend. Physical Access Provisioning and Deprovisioning in Phase 3 adds a same-day removal on a separation.
- Badge events do not yet come back to KESTREL, so a sign-in is not yet compared with a badge. Physical-Logical Access Correlation adds that feed from the PSO in Phase 3.
