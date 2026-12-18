# Delivery: The Alternate Site's Separation from the Data Center

> **Notional.** KESTREL is fictional, and so is this delivery. It records what the parent organization would plausibly confirm, on the demo clock.

| Field | Value |
|---|---|
| Party | The parent organization's alternate site facilities manager |
| Delivered | A written statement of the alternate site's power, network carriers, and operating staff, and how each differs from the mission data center's |
| Delivery date | DATE-PENDING |
| Received by | Platform Team, with ISSM Marcus Oyelaran |
| Unblocks | RC-2.3.2 |

## What Was Delivered

KESTREL asked whether anything the alternate site depends on is shared with the mission data center. The facilities manager confirmed that the site draws power from a different utility feed and has its own generators. It reaches KESTREL over two carriers, neither of which serves the data center's building. The site's own staff run its facilities, and KESTREL's Platform Team administers its equipment remotely.

## What It Allows KESTREL to Build

- The alternate site as its own failure domain in the redundancy register, so a Veeam copy there counts as separate from the data center (RC-2.3.2).

## Limits and Open Terms

- The two sites share KESTREL's directory and its Tier 0 accounts. The object-locked bucket's compliance-mode retention is what keeps a compromised account from removing those copies.
- The statement is re-confirmed at each annual Contingency Plan review, or sooner if the site changes carriers or power.
