# ASR-2030-03-F03: The Board's Decision on the Security Workspace's Key

> **Notional system.** KESTREL is fictional. This record shows what a program's answer to an assessor's finding on a missed board decision holds.

| Field | Value |
|---|---|
| Finding | ASR-2030-03-F03 of SCA-2030-07, delivered 2030-07-24, Low, due 2030-10-31 |
| Control | SC-28(1) |
| Decided | 2030-08-12, on the demo clock, in CCB-2027-211 |
| Decided by | The Configuration Control Board, chaired by Ruth Castellanos, chief engineer |
| Brought by | Owen Pritchard and Lena Marsh, Tier 0 administrators, with Marcus Oyelaran, ISSM |
| Recorded in | [Key Management Plan](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan), Section 2, version 1.12.3 |

## What the SCA Found

The Log Analytics workspace holds every cloud security log under Microsoft-managed keys. KMP Section 2 carried the choice as an open item for the board from version 0.12 of 2028-01-14. No decision, exemption, POA&M item, or risk acceptance followed. The SCA recommended that the board decide between a dedicated cluster and a recorded exemption.

The finding is correct. The board let the item wait 30 months, and no monthly decision log review raised it, since it was a plan open item rather than a condition in the log.

## The Choice

The board weighed two options. On one hand, a recorded exemption costs nothing and closes the finding at once. Splunk holds the record copy of these logs under KESTREL's own keys, which is why the SCA rated the finding Low.

On the other hand, the workspace takes about 185 GB a day of planned cloud volume, from the 17 cloud sources in `infra/splunk/sources.yaml`. That volume sits above the dedicated cluster's 100 GB commitment tier, so the cluster changes the billing more than it adds to it. An exemption would also leave SC-28(1) resting on a key KESTREL does not control, for logs an adversary would most want to alter.

The board therefore chose a dedicated cluster under a `security-workspace` key, held and rotated under KMP Section 2 like every other customer-managed key in the key register.

## What Follows

| Step | Owner | Due |
|---|---|---|
| Confirm Azure Government offers a dedicated cluster with a customer-managed key, and the commitment tier's terms | Platform Team (Tier 0 administrators) | 2030-09-15 |
| Build the cluster and the key in OpenTofu, and link the security workspace to it | Platform Team (Tier 0 administrators) | 2030-10-15 |
| Confirm new records are encrypted under the key, and record the link in the key register | Platform Team (Tier 0 administrators), with the ISSM | 2030-10-31 |

The board's condition on CCB-2027-211 holds all three steps, due 2030-10-31. The program asks for a POA&M item to carry them, since a lane in this run allocates no POA&M ID.

Data ingested before the link stays under Microsoft-managed keys until its retention ends. That residue is the weak point of this choice. It leaves the existing records under Microsoft's keys for their full retention, and only the passage of that retention removes it.

## Status

The board's decision answers the finding's recommended action. F03 stays open until the cluster is linked, and the SCA judges it closed at its next key cycle.
