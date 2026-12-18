# DI-1.4.2: Operational Security Integration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-1.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since the outcome's AC-6(1) claim rests on DI-1.4.1 |

## What Was Done

The inventory's context now reaches each security workflow where it acts. A new export step flattens the Assets export into the rows reconcile.py already reads. From those rows it writes Enterprise Security's asset lookup. Each asset's priority comes from its mission criticality, its business unit is its owning team, and its category carries segment, environment, and exposure. Every alert on the asset carries that context, which is how the CSSP's analysts see it.

The configuration drift job reads the same rows to rate and route its findings. A register, `infra/inventory/operations.yaml`, records each workflow that reads the inventory, what it reads, and what that changes. These are SOC monitoring, configuration findings, vulnerability tiering, and incident severity. Its check confirms the file each one names uses the tags it claims.

Items to confirm on a live system:
- Enterprise Security accepts the lookup as the kestrel_assets asset source with the fields it writes, owned by the Security Team, by 2028-12-15.
- The Assets object schema names its identifying attributes as the export reads them, owned by the Platform Team, by 2028-12-15.

## Artifacts

| Artifact | Kind |
|---|---|
| [The export](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/assets_export.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/test_assets_export.py) | Real, in this repository |
| [The operations register](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/operations.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/check_operations.py) | Real, in this repository |
| The asset lookup in Enterprise Security | Notional, would exist in a live system |

## How It Was Verified

- The export's test confirms the rows keep the schema's tag names and status, the lookup leaves out a retired record, and a mission-critical host is critical priority under its owning team.
- The operations check passes, and the test rejects 5 broken registers, such as a workflow claiming a tag its file never uses.
