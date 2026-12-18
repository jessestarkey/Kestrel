# Delivery: Roster Import at the Alternate Site's Facility

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery would plausibly contain, so the activities that waited on it can be built.

| Field | Value |
|---|---|
| Parties | The parent organization's facility security office at the alternate site |
| Delivered | An amendment to the facility agreement accepting KESTREL's daily alternate site roster as the source of access to KESTREL's cage (notional) |
| Delivery date | DATE-PENDING |
| Received by | Security Team, with the Platform Team |
| Decision log | [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |

## What the Facility Delivered

The facility agreed to three terms for KESTREL's cage at the alternate site.

- **Source of authority.** Only people named in the alternate site roster reach the cage unescorted. The facility's own staff reach it only escorted, under the facility agreement.
- **Import and matching.** The facility's badge office reads the roster from the Physical Access Roster request, checks its hash, and links each CAC to its row by the DoD ID number, as the PSO's offices do.
- **Removal.** A person absent from the roster loses access to the cage at the next import.

## What It Allows KESTREL to Build

- PACS-to-Identity Platform Integration, whose roster now drives access to KESTREL's cage at the alternate site.

## Limits and Open Terms

- The facility imports weekly rather than daily, since the cage is visited rarely. A departure therefore relies on the facility's own visitor control until the next import, and Phase 3's same-day removal covers this site too.
