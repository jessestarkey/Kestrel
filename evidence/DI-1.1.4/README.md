# DI-1.1.4: Asset Inventory Dashboard

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-1.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-8 (partial), CM-8(3) (partial) |

## What Was Done

The inventory dashboard shows how complete the asset inventory is after each hourly sync. It reports coverage overall and by owning team, the share of assets carrying every required tag, and the drift awaiting the next sync.

It also lists each unmanaged asset with its owning team and missing tags, and each subscription outside the KESTREL management group. Its figures come from the reconciler's own decisions, so the dashboard and the sync cannot disagree.

The dashboard is published on the program site, built from the notional sample exports the reconciler's tests use. CMP Section 1 records who reviews it and when.

Items to confirm on a live system:
- The hourly sync writes its three exports where the dashboard job reads them, owned by the Platform Team, by 2028-09-30.

## Artifacts

| Artifact | Kind |
|---|---|
| [The dashboard summary](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/dashboard.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/test_dashboard.py) | Real, in this repository |
| [The site page builder](https://github.com/jessestarkey/Kestrel/blob/main/tools/site/asset_dashboard.py), published as the [Asset Inventory Dashboard](https://jessestarkey.github.io/Kestrel/asset-inventory/) | Real, in this repository |
| [The sample discovery and inventory exports](https://github.com/jessestarkey/Kestrel/tree/main/infra/inventory/fixtures) the page is built from | Notional sample, filed here to show its content |
| [CMP, Section 1, Provisioning and Secure Defaults](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#1-provisioning-and-secure-defaults) | Real, in this repository |
| The dashboard built from each hourly sync of the live inventory | Notional, would exist in a live system |

## How It Was Verified

- The dashboard test confirms the sample's coverage, tagging, drift, unmanaged, and unsanctioned figures, and that a reconciled estate reads as complete.
- The site page builds from the sample exports without error.
