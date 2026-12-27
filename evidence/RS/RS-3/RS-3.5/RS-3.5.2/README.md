# RS-3.5.2: Spillage Containment and Access Suspension

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-12-13, on the demo clock |
| Story | [RS-3.5](https://github.com/jessestarkey/Kestrel/issues/1268) |
| Issue | [#1270](https://github.com/jessestarkey/Kestrel/issues/1270) |
| Performed by | Security Team (ISSM), with the owning teams |
| Approved by | Configuration Control Board, [CCB-2027-156](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-9, IR-9(4) |

## What Was Done

Each copy class in the spillage register names two containment steps, in order. First, the owning team stops replication, so the copy count stops growing. Examples are pausing the backup copy jobs, the zone's replication, synchronization clients, and mail forwarding. Second, the team suspends the accounts and access paths that reached the spill, such as a deny statement on the affected prefixes or a suspended mailbox.

Accounts and mailboxes are suspended rather than deleted, so the exposure record the PSO needs survives. An aircraft carrying an affected model is held only once it lands, never in flight, which keeps the fleet containment rule. Only the PSO and the AO release a held copy or account, and IRP Section 6 states both rules.

Items to confirm on a live system:
- That each suspension step, such as the bucket policy deny and the mailbox hold, takes effect within an hour in the first spill exercise.

## Artifacts

| Artifact | Kind |
|---|---|
| [The spillage register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/spillage.yaml), stop_replication and suspend fields, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/check_spillage.py) | Real, in this repository |
| [IRP, Section 6](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#6-classified-data-spillage-notification), containment | Real, in this repository |

## How It Was Verified

- The check confirms every class names how replication stops and how access is suspended, and that only the PSO and the AO release a hold.
- It confirms the fleet's onboard copies are held only on the ground.
- Its test rejects a release by the ISSM alone and an aircraft held in flight.
