# DA-3.13.3: KMP Periodic Review and Revision

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-07-18, on the demo clock |
| Story | [DA-3.13](https://github.com/jessestarkey/Kestrel/issues/1068) |
| Issue | [#1071](https://github.com/jessestarkey/Kestrel/issues/1071) |
| Performed by | Platform Team (Tier 0 administrators) |
| Approved by | Configuration Control Board, [CCB-2027-122](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-3(6) (full) |

## What Was Done

The Tier 0 administrators held the KMP's first periodic review as Phase 2 opened, ahead of its annual date of 2029-03-01. The review compared each section with what Phase 1 built, and checked every activity each section traces against the board. Every change to the plan's cryptographic mechanisms already goes through the Configuration Control Board as a plan revision, which is what CM-3(6) asks. The review keeps that true by naming the triggers that force a revision between annual reviews.

## Findings

| Finding | Section | Correction |
|---|---|---|
| The Document Control table named SIP version 0.28, although the SIP is at 1.2 | Document Control | Now names SIP 1.2 |
| Section 1 said six uses ran on an unidentified module, but the inventory lists seven, since the backup key manager was added after the count | 1 | Now says seven, each an open finding of the estate scan |
| Section 1 said scanning for what slips past enforcement starts in Phase 2, with no procedure | 1 | Replaced by the estate scan and its findings register (DA-3.1.3) |
| Section 2 traced DA-3.1.4, which the SIP records as not applicable, since KESTREL protects no classified information | 2 | Removed from the trace. Purpose and Scope already records why |
| Section 3 traced only AP-2.13.1, though its image signing text also carries the pipeline signing and the verification at admission | 3 | Now traces AP-2.13.1 to AP-2.13.3 |
| Section 3's escrow paragraph named only backup keys, with no register or runbook | 3 | Now names three escrowed classes, the register, and the runbook (DA-3.5.4) |
| Section 4 had no inventory metadata rule or dashboard | 4 | Added Inventory and dashboard (DA-3.9.2) |
| Section 5 traced DA-3.10.1 but not DA-3.10.2, whose workload grants and just-in-time access it describes | 5 | Now traces both |
| A revision trigger named the cryptographic inventory's completion in Phase 2, although the inventory was finished in Phase 1 | Periodic Review | Now names the dated CNSA 2.0 sequence, and adds estate scan findings that change the baseline |

Two items stay open, since neither belongs to this review to close. The dated CNSA 2.0 transition sequence waits on its own activity, which is in progress. The security workspace's key, open since January 2028, still needs the Configuration Control Board's decision between a dedicated cluster and a recorded exemption. The review asks the board to decide it at its next meeting, since the item has now passed two quarters.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Key Management Plan](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan), its Periodic Review and Revision section, and each correction above | Real, in this repository |
| The next annual review's issue on the board | Notional, scheduled through the recurring cycles |

## How It Was Verified

- Every activity each section traces exists in the SIP's dependency file, and every Phase 1 activity of the outcomes the plan holds is traced, except the remote access activities CMP Section 10 holds.
- The TLS, inventory, renewal, lifecycle, separation, escrow, estate, and findings checks that read the plan all pass on the revised text.
