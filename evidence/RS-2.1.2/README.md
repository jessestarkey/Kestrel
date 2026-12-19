# RS-2.1.2: Automated Context/Asset Enrichment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RS-2.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-5(1) (full), in part |

## What Was Done

Enrichment stays one path. The same enrich action that DE-3.1.4 built now adds nine fields, each from one authoritative source, to both triage requests and incident records. They are the asset's owner, team, mission criticality, and containment disposition from Assets, and the data classification from the data catalog.

The other four are the network segment from the segment lookup, the identity's directory record, prior incidents on the entity in the last 180 days, and changes in the last 24 hours.

Each field says what happens when its source is empty. An empty owner opens an inventory defect in the Platform Team's Assets queue, and an undecided containment disposition holds any isolation for the ISSM. An unrated asset is treated as mission-essential until its owner rates it.

Items to confirm on a live system:
- That SOAR's Assets connector reads the containment-disposition attribute once the inventory sync writes it, owned by the Platform Team, at the next inventory sync after merge.

## Artifacts

| Artifact | Kind |
|---|---|
| [The automation register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/automation.yaml), the enrichment list | Real, in this repository |
| [The automation check](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/check_automation.py) and its test | Real, in this repository |
| [The Assets schema](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/assets-schema.yaml), with the containment-disposition attribute | Real, in this repository |
| Enriched incident records | Notional, would exist in a live system |

## How It Was Verified

- The automation check confirms every enrichment field names its source and its handling when empty, and that an empty owner opens an inventory defect.
- Its test rejects a field with no source, an empty owner left blank, and a record with no containment disposition.
