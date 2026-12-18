# DA-1.1.2: Database Classification and Integration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DA-1.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Data Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-16 (partial) |

## What Was Done

Every database store in the discovery scope now has its columns labeled in one register, `infra/catalog/columns.yaml`. Each column carries the CCSD row it holds.

Azure SQL has a native classification feature, so the analyst portal's database carries the same labels inside it. `columns.py` renders an `ADD SENSITIVITY CLASSIFICATION` statement for each column, with the row's marking as the label and the row as the information type. The portal's first migration in Phase 2 applies it. The catalog's read-only identity reads the labels back on each sweep from `sys.sensitivity_classifications`. PostgreSQL has no such feature on the managed service, so Dependency-Track's and Confluence's columns are labeled as catalog tags alone, and the register says why.

The reconciliation compares each sweep's export with the register and the catalog's column tags. A column with no label, a different label, a label the register lacks, or a catalog tag naming another row is a finding. DMP Section 1 describes the labels. The portal database's scope entry now lists row 2, since it holds detections under review.

Items to confirm on a live system:
- That the catalog identity is granted VIEW ANY SENSITIVITY CLASSIFICATION on the portal database.
- That OpenMetadata's Azure SQL connector reads the native labels, or else that the sweep's export job reads them.

## Artifacts

| Artifact | Kind |
|---|---|
| [The column register](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/columns.yaml) and [its renderer and check](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/columns.py), with its test | Real, in this repository |
| [The rendered classification script](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/sql/portal-database-classification.sql) | Real, in this repository |
| [The discovery scope](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/stores.yaml) | Real, in this repository |
| [DMP, Section 1](https://github.com/jessestarkey/Kestrel/wiki/Data-Management-Plan#1-data-classification-and-access-attributes) | Real, in this repository |
| The first sweep's export of the portal database's labels | Notional, would exist in a live system |

## How It Was Verified

- The column check confirms every database store has an entry, every column carries a row its store may hold, and the rendered script is current.
- Its test rejects a store left out and a column on a row the store may not hold, and raises each of the five sweep findings from a broken export.
