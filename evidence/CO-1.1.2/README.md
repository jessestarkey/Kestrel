# CO-1.1.2: Requirement-to-Control Mapping and Gap Analysis

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [CO-1.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (PMO ISSE), Jordan Ellery |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

The PMO ISSE broke each instrument into 29 testable requirements, never stopping at the level of a whole instrument. Each requirement names the SADD outcomes and SCTM controls that satisfy it, or the provider KESTREL inherits it from. The SCTM keeps the implementation, so the register restates none of it.

Read against the board on the day the mapping ran, 20 requirements are met, 7 rest on outcomes still in build, 1 is inherited outright from the parent organization, and 1 is a gap. The gap is DoDM 8140.03's coding of each cyber workforce position and tracking of its holder's qualification. The ISSM owns it, and Security Awareness and Training Program absorbs it at its next annual review, by 2029-06-30. Two requirements on validated cryptography still carry the open POA&M item for six unconfirmed modules, so the register shows them as met with that weakness open. The AI slice adds 25 requirements, with three owned gaps on voluntary instruments.

## Artifacts

| Artifact | Kind |
|---|---|
| [The regulatory requirement register](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/regulatory.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/check_regulatory.py) and its test | Real, in this repository |
| [Regulatory Compliance Mapping](https://github.com/jessestarkey/Kestrel/wiki/Regulatory-Compliance-Mapping), generated from the register | Real, in this repository |
| [The Compliance Program Plan, Section 1](https://github.com/jessestarkey/Kestrel/wiki/Compliance-Program-Plan#1-regulatory-and-framework-requirement-mapping) | Real, in this repository |

## How It Was Verified

- The check fails if a requirement names an outcome the SADD lacks, a control outside the SCTM, a provider outside the provider register, or a POA&M item that is closed.
- It fails if a requirement names both a gap and an outcome, if an instrument is never decomposed, or if a gap has no owner, route, or target, or has passed its target.
- Running the check with --status reads each requirement's state from the project board, and gave the counts above.
- Its test rejects 26 broken copies, each for its own reason.
