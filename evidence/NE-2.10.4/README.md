# NE-2.10.4: Content Inspection/Filtering Prior to Transfer

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-2.10](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-4(8) (partial), AC-4(15) (partial), AC-4(17) (partial), AC-4(31) (partial) |

## What Was Done

The provider's guard filters every transfer, and KESTREL inherits that filtering. The transfer gateway now adds its own inspection before it stages a baseline going up and before it delivers a product coming down. Each file is scanned for malware on the gateway host first.

The inspection then checks five things. The file's own bytes must show the type it was declared as. Its structure must match its release rule or the product schema, and a baseline's manifest must list every member with a matching digest and a signature bundle. Every record must carry an allowed marking. No dirty word from KESTREL's list may appear, and the file must be within its size limit.

Each file gets one of four outcomes. It is released, or stripped of fields its schema does not allow and then released, or quarantined, or blocked. A higher classification marking in a product coming down is quarantined as a possible spill, which starts the IRP's spillage response. Each direction has a single source and destination pair, which the guard authenticates at both ends. Each result is written as the transfer's log record.

Items to confirm on a live system:
- The provider's guard filters and dirty word list for each flow, as the provider confirms them, owned by the Security Team, by 2029-06-30.
- The first transfers' inspection records in Splunk, owned by the Platform Team, by 2029-09-30.

## Artifacts

| Artifact | Kind |
|---|---|
| [The gateway's inspection](https://github.com/jessestarkey/Kestrel/blob/main/infra/transfer/gateway_inspect.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/transfer/test_gateway_inspect.py) | Real, in this repository |
| [KESTREL's dirty word list](https://github.com/jessestarkey/Kestrel/blob/main/infra/transfer/dirty-words.yaml), with invented terms | Real, in this repository |
| [The cross domain register](https://github.com/jessestarkey/Kestrel/blob/main/infra/transfer/cds.yaml) | Real, in this repository |
| [The cross domain check](https://github.com/jessestarkey/Kestrel/blob/main/infra/transfer/check_cds.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/transfer/test_check_cds.py) | Real, in this repository |
| The provider's guard filters | Notional, held by the provider |

## How It Was Verified

- The inspection test builds 18 transfers at run time and confirms each gets the outcome its rules require.
- A tampered model, an unlisted member, a missing signature, a mislabeled type, and a missing marking are each blocked.
- A SECRET banner and a dirty word are each quarantined, and extra fields in a product are stripped.
- The cross domain check fails if the gateway's spill markings omit SECRET or TOP SECRET, or if the dirty word list is missing.
