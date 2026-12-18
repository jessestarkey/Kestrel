# NE-2.10.3: Policy-Based Automated Transfer Release

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-2.10](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Program Office (PMO ISSE) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-4(12) (partial) |

## What Was Done

Signed baselines and reference data updates go up often enough that a human queue for each file would slow fielding. KESTREL therefore asks the provider to load two release rules on the guard. One releases a Certification to Field approved baseline archive, and the other a reference data update.

Each rule is a narrow allow-list on the one source and destination pair, from the transfer gateway to the IL6 enclave's baseline drop point. Each keys on the file's own verified type, a tar header or a JSON document, never its name. Each also fixes the structure, the marking, a size limit, and the signature and approval the file must carry. A transfer that matches no rule goes to human review instead. No rule releases anything coming down.

Splunk raises any automatic release under a rule KESTREL never asked for, or on the wrong flow. The provider's assessor reviews the rule set before it is loaded.

Items to confirm on a live system:
- The rules as the guard holds them, read back from the provider after loading, owned by the Platform Team, by 2029-06-30.

## Artifacts

| Artifact | Kind |
|---|---|
| [The cross domain register](https://github.com/jessestarkey/Kestrel/blob/main/infra/transfer/cds.yaml) | Real, in this repository |
| [The cross domain check](https://github.com/jessestarkey/Kestrel/blob/main/infra/transfer/check_cds.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/transfer/test_check_cds.py) | Real, in this repository |
| [The gateway's inspection](https://github.com/jessestarkey/Kestrel/blob/main/infra/transfer/gateway_inspect.py), which recognizes each rule's type | Real, in this repository |
| [The cross domain detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/cds-transfers.yaml) | Real, in this repository |
| [The reassessment delivery](../NE-2.10.6/delivery-reassessment.md), covering the assessor's review of the rules | Notional |

## How It Was Verified

- The cross domain check fails if a rule releases high to low, leaves the one source and destination pair, or names a type the gateway cannot verify.
- It fails if a rule lacks a marking, a size limit, a structure, or Certification to Field.
- Its test rejects 19 broken registers, each for its own reason.
