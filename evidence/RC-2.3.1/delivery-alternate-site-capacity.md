# Delivery: Alternate Site Capacity for the Locked Backup Copy

> **Notional.** KESTREL is fictional. This record stands in for an amendment a live program would file. The parties are real roles, and no agreement number is real.

| Field | Value |
|---|---|
| Party | The parent organization, which hosts KESTREL's alternate site under a facility agreement |
| Delivered | An amendment to the facility agreement (notional), and the space, power, and network port it names |
| Date | DATE-PENDING |
| Received by | PM Dana Whitfield, with the Platform Team |
| Closes | The provider register's item `alt-site-backup-capacity` |

## What Was Delivered

The parent organization amended the alternate site's facility agreement to host three NetApp StorageGRID storage nodes in KESTREL's cage. The amendment covers rack space, power on two separate feeds, cooling, and ports on the alternate site's backup segment, alt-backup. Until this amendment, KESTREL's grid had one site, the data center, which NetApp built under supplier contract C16. NetApp installed the three nodes under the same contract, and they joined the grid as its second site and an alternate site storage pool. The parent organization's facility staff confirmed the installation.

The nodes hold the data center's backup copy under S3 Object Lock in compliance mode. Their bucket, kestrel-backup-alt, keeps two replicated copies on these nodes and none on the data center's nodes, so a loss of the data center leaves both.

## What It Allows

The veeam_jobs role can add the object-locked bucket as a Veeam repository, and the copy job sends each restore point there over F19. Every Veeam backup set then has a copy no account can unlock, which RC-2.3.1 requires.

## Limits and Open Terms

- The amendment sizes the nodes for the 4-hour systems' copies under their 365-day lock. When the 24-hour and 7-day systems join in Phase 2, the Platform Team must confirm the capacity again before their jobs reach this bucket.
- The parent organization's escort rules apply to every visit, so replacing a failed drive needs a scheduled visit. A failed drive does not put a copy at risk, since the ILM rule keeps two copies.
- The facility agreement still expires on 2029-01-10 with the parent organization's authorization, and the amendment ends with it.
