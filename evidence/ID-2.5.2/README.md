# ID-2.5.2: Adaptive, Risk-Based Access Policy Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-2.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the Program Office (PMO ISSE) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-3(13) (partial), AC-2(11) (partial) |

## What Was Done

AMP Section 7's decision table now names what enforces each decision. Seven rows are Conditional Access policies in the Entra root, and the partner network and badge rows wait for Phase 3.

The table gained the program office row, and a paragraph that sets the posture terms each outside party must meet. A managed device needs an encrypted disk, a supported and patched operating system, and running endpoint protection.

The adaptive access register holds the same decisions. The check fails if the register and the table differ, if a named policy is missing from the Entra root, or if a party reaches applications the remote access register does not give it.

Items to confirm on a live system:
- None beyond the deployment items, since the decisions are read from the plan and the code.

## Artifacts

| Artifact | Kind |
|---|---|
| [The adaptive access register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/adaptive-access.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_adaptive_access.py), with its test | Real, in this repository |
| [AMP Section 7](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan) | Real, in this repository |

## How It Was Verified

- The adaptive access check passes, and its test rejects a decision the AMP does not hold, a missing decision, and program office staff given the desktops.
