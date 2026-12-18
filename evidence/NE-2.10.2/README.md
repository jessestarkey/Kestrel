# NE-2.10.2: CDS Transfer Request and Approval Workflow

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-2.10](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (PMO ISSE), with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-46 (partial), CA-3(6) (partial) |

## What Was Done

Every cross domain transfer now starts as a request in the service desk's Cross Domain Transfer Requests queue. A request names the requester, the flow, the content and its type, its size, its source and destination, its marking, and its justification. The solution releases nothing a request has not authorized.

Each direction has its own approver. The PMO ISSE approves each baseline going up, and only after Certification to Field has approved that baseline. The IL6 enclave's release authority approves each product coming down, after the enclave's own release review. Nobody approves their own request, and no approver holds a requester role for the same direction.

Splunk raises any transfer the gateway or the guard released without an approved request, or with the requester as approver. Transfers then stop until the Security Team and the provider find how it happened.

Items to confirm on a live system:
- The service desk's request type, its fields, and its approval step, owned by the Program Office (PMO ISSE), by 2029-03-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The cross domain register](https://github.com/jessestarkey/Kestrel/blob/main/infra/transfer/cds.yaml) | Real, in this repository |
| [The cross domain check](https://github.com/jessestarkey/Kestrel/blob/main/infra/transfer/check_cds.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/transfer/test_check_cds.py) | Real, in this repository |
| [The cross domain detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/cds-transfers.yaml) | Real, in this repository |
| The request queue and its first requests | Notional, would exist in a live system |

## How It Was Verified

- The cross domain check fails if a direction has no approver, or if its approver is one of its requester roles.
- It fails if a baseline can be approved before Certification to Field, or if self-approval is allowed.
- The Splunk render and its check pass with the unapproved release detection.
