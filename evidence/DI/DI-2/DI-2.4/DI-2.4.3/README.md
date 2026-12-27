# DI-2.4.3: Support Agreements and Spare Parts

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-05-12, on the demo clock |
| Story | [DI-2.4](https://github.com/jessestarkey/Kestrel/issues/214) |
| Issue | [#217](https://github.com/jessestarkey/Kestrel/issues/217) |
| Performed by | IT Operations |
| Approved by | Configuration Control Board, [CCB-2027-103](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | MA-6 (full) |

## What Was Done

Each component whose failure the mission cannot absorb now has a support entry. These are the HSMs, the hub firewalls, the identity servers' hosts, the fabric, the time servers, the object store, the backup repositories, and from Phase 3 the ground control stations. Each names its supplier from the supplier register, its agreement's replacement time, the spares held at each site, and its rebuild time.

The recovery objective comes from the business impact analysis. A check confirms the faster of the agreement and the spare, plus the rebuild, fits inside that objective's recovery time. The HSMs, for example, have next business day replacement, which cannot meet four hours, so an uninitialized spare sits in each site's Tier 0 safe.

The entries found a gap. No contract covers the server hardware under the KVM hosts or the Veeam repositories, since the supplier register lists no server hardware vendor. Free cluster capacity and spare drives carry them today, and the check requires a spare wherever no hardware agreement exists.

Item to confirm on a live system: each agreement's terms against the signed contract.

## Artifacts

| Artifact | Kind |
|---|---|
| [The support register](https://github.com/jessestarkey/Kestrel/blob/main/infra/maintenance/support.yaml) | Real, in this repository |
| The signed support agreements | Notional, would exist in a live system |

## How It Was Verified

The maintenance check passes against the supplier register and the business impact analysis, and its test rejects a spare too slow for a four-hour objective and a component with neither agreement nor spare.
