# Delivery: Region Pairing and Geo-Replication in Azure Government

> **Notional.** KESTREL is fictional, and so is this delivery. It records what the IL5 cloud provider would plausibly confirm, on the demo clock. No support case number here is real.

| Field | Value |
|---|---|
| Party | The IL5 cloud provider, Azure Government support |
| Delivered | A written confirmation of US Gov Virginia's paired region, that geo-redundant storage replicates there inside the IL5 audit scope, and that cross-region restore for PostgreSQL Flexible Server is not offered in KESTREL's regions |
| Delivery date | DATE-PENDING |
| Received by | Platform Team, with ISSM Marcus Oyelaran |
| Unblocks | RC-2.3.2 |

## What Was Delivered

KESTREL could not confirm from Microsoft's public pages which region US Gov Virginia pairs with, or whether geo-redundant backup for PostgreSQL Flexible Server reaches a second Azure Government region. Azure Government support confirmed that geo-redundant storage in US Gov Virginia replicates to its paired region inside the IL5 audit scope. Microsoft states that this replication is usually less than 15 minutes behind, with no guaranteed figure. Support also said that geo-redundant backup is not offered for the Flexible Server configuration KESTREL runs.

## What It Allows KESTREL to Build

- The evidence store's copy in the paired region, counted as a separate failure domain with a 15-minute window (RC-2.3.2).
- Gap RG-001, which plans a nightly export of the two four-hour databases into the Arizona store in place of geo-redundant backup.

## Limits and Open Terms

- The 15-minute figure is a typical value, not a service level. The register uses it as the window, and a live system reads the storage account's last sync time to confirm it.
- If geo-redundant backup becomes available for Flexible Server, RG-001 can close by turning it on instead of the export.
