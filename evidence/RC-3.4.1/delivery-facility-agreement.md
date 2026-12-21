# Delivery: Alternate site facility agreement

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from the parent organization would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | The parent organization, which hosts KESTREL's alternate site |
| Delivered | The signed facility agreement FA-KESTREL-01, the facility's utility and access records, and its continuity of operations annex for the site (notional) |
| Delivery date | DATE-PENDING |
| Received by | Platform Team |
| Unblocks | RC-3.4.1 |

## What Was Delivered

The parent organization delivered three documents. First, the facility agreement, which names the program manager and the chief engineer as the only people who may activate the site. It commits the facility to run KESTREL's 4-hour services within 4 hours of activation and to ready ten work seats within 24 hours. Second, the facility's utility record, which shows it draws power from a different utility and substation than the data center. Third, the annex to its continuity of operations plan, which ranks KESTREL ahead of the facility's non-essential tenants in an area-wide emergency.

## What It Allows KESTREL to Build

- The alternate site register, `tools/contingency/alternate-site.yaml`, with the agreement's terms and the separation analysis (RC-3.4.1).
- The CP's Section 6, which states the agreement's terms and the staging the check holds to the backup coverage baseline.

## Limits and Open Terms

- The agreement is reviewed each year with the CP. A change in the facility's tenants or utility reopens the separation analysis.
- The agreement covers the facility only. The recovery spokes in US Gov Arizona rest on the IL5 cloud provider's existing authorization, not on this agreement.
