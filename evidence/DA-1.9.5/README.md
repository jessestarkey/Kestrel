# DA-1.9.5: DMP Periodic Review and Revision

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-07-18, on the demo clock |
| Story | [DA-1.9](https://github.com/jessestarkey/Kestrel/issues/998) |
| Issue | [#1003](https://github.com/jessestarkey/Kestrel/issues/1003) |
| Performed by | Data Team lead |
| Approved by | Configuration Control Board, [CCB-2027-122](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-12 (partial) |

## What Was Done

The Data Team lead held the DMP's first periodic review as Phase 2 opened, ahead of its annual date of 2029-05-12. The review compared each section with what Phase 1 built and with the registers the plan points to. It also checked the retention schedule and minimization rules against the CCSD, which the schedule check confirms on every change. No retention period, schedule citation, or minimization rule needed to change, so the intelligence mission leads and the privacy officer were not asked to re-approve.

## Findings

| Finding | Section | Correction |
|---|---|---|
| The Document Control table named SIP version 1.0, although the SIP is at 1.2 | Document Control | Now names SIP 1.2 |
| The phasing note still spoke of approval in late Phase 1 as a future event, and listed the labels and provenance ledger as yet to come | Phasing | Now says what applies today and what takes effect during Phase 2 as each component is built |
| Section 2 said two feeds were active in Phase 1 | 2 | Now says two feeds are active as Phase 2 opens. The source register still lists those two, and only those, as active |
| The purge method let media leave KESTREL after a purge alone, which the new media sanitization rule forbids | 5 | Purge is now for reuse inside KESTREL, and media leaving is destroyed. Both methods now require a signed certificate |
| The delete method said media leaving service is purged, though the sanitization procedures now choose the method by media type | 5 | Now points to Media Protection Procedures Section 3 |
| The plan traced none of its own authoring, approval, or review activities | Purpose, Approval, Review | Each now carries its trace |
| A planned feed becoming active did not trigger a revision, though it changes what the plan governs | Periodic Review | Added as a revision trigger |

The component records officer's confirmation of the mission data schedule items is still pending, so those classes stay Notional and none is disposed of early. That condition is unchanged by this review.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Data Management Plan](https://github.com/jessestarkey/Kestrel/wiki/Data-Management-Plan), its Periodic Review and Revision section, and each correction above | Real, in this repository |
| [`tools/dmp/dmp.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/dmp/dmp.yaml), the purge, destroy, and delete methods | Real, in this repository |
| The next annual review's issue on the board | Notional, scheduled through the recurring cycles |

## How It Was Verified

- The retention schedule check passes on the revised schedule, and its test still rejects all 14 broken copies.
- The page generator confirms the plan's retention, disposition, and minimization tables match the file.
- The media check confirms the methods the sanitization procedures use are DMP methods with the right NIST SP 800-88 category.
