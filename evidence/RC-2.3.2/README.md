# RC-2.3.2: Geographic Redundancy

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RC-2.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CP-9(3) (full), CP-9(5) (full) |

## What Was Done

Separation is about shared failure, not distance. A new redundancy register names five failure domains: the data center, the alternate site, US Gov Virginia, US Gov Arizona, and Virginia's paired region. Each names its site, its platform, and the credentials that administer it. The parent organization confirmed that the alternate site shares no power or carrier with the data center, and the IL5 provider confirmed the paired region's scope.

Every Veeam backup set already copies to the alternate site and to the Arizona backup store, and the copy job runs as each restore point completes. The register maps each repository to its domain, and each system protected another way names its own copies and transfer window. Every window must be no longer than the system's recovery point.

The analysis found one gap. Point-in-time restore keeps the two four-hour PostgreSQL databases in US Gov Virginia, so a regional loss would leave no copy of either. Geo-redundant backup is not offered for their configuration, so gap RG-001 plans a nightly verified export into a locked container in the Arizona store by 2029-03-31. The Arizona store and its private endpoint already exist, so the recovery spoke needs no change.

Contingency Plan Section 4 lists each system's copies and their windows, and the RG-001 gap.

Items to confirm on a live system:
- The evidence store account's last sync time stays within 15 minutes over a month, owned by the Platform Team, by 2029-02-28.
- The Veeam copy job's lag to each target over a month, read from its sessions, owned by the Platform Team, by 2029-02-28.

## Artifacts

| Artifact | Kind |
|---|---|
| [The redundancy register](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/redundancy.yaml) | Real, in this repository |
| [The redundancy check](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/check_redundancy.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/test_check_redundancy.py) | Real, in this repository |
| [The jobs register](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/jobs.yaml) and [the backup store's OpenTofu](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/backup/main.tf) | Real, in this repository |
| [The Contingency Plan](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan), Section 4 | Real, in this repository |
| [The alternate site delivery](delivery-alternate-site-separation.md) and [the provider delivery](delivery-il5-paired-region.md) | Notional |

## How It Was Verified

- The redundancy check fails if a Veeam job's copy is not immediate, or lacks an on-premises or a cloud target in another domain.
- It fails if any window exceeds its recovery point, or if a protected system is neither placed nor in a gap.
- It fails if the store leaves US Gov Arizona, or if the Contingency Plan's placement rows differ from the register.
- Its test rejects 13 broken copies, each for its own reason.
