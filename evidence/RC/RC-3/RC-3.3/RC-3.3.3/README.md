# RC-3.3.3: DR Exercise Findings Remediation and Plan Update

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-12-31, on the demo clock |
| Story | [RC-3.3](https://github.com/jessestarkey/Kestrel/issues/1328) |
| Issue | [#1331](https://github.com/jessestarkey/Kestrel/issues/1331) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-159](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CP-4 (partial) |

## What Was Done

Every exercise finding is now logged against what is responsible for it, with an owner and a due date before that exercise's next cycle. A CP section finding revises the plan, and a procedure finding revises the procedure. An architecture finding is carried by its POA&M item, and a missed objective by a gap in the objective validation register.

The tabletop's five findings were routed this way. Two were closed by revising the CP. Section 3 now makes every restore, standbys included, wait for the IRP's clean-state gate. Section 7 now names the chief engineer as backup for telling a partner of a delayed release. The monitoring order and the printed call tree stay open, due by 2029-05-31 and 2029-03-31. The Arizona prerequisites are carried by POAM-2028-002 rather than a new item.

These findings stay apart from the IRP's improvement register, since they feed the CP and its owner.

## Artifacts

| Artifact | Kind |
|---|---|
| [The exercise register](https://github.com/jessestarkey/Kestrel/blob/main/tools/contingency/exercises.yaml), findings section | Real, in this repository |
| [CP Sections 3, 5, and 7](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan) | Real, in this repository |
| [The contingency plan register](https://github.com/jessestarkey/Kestrel/blob/main/tools/contingency/plan.yaml), partner disclosure rule | Real, in this repository |

## How It Was Verified

- The check confirms each finding names a real CP section, procedure, POA&M item, or objective gap, has an owner, and is due before its exercise's next cycle.
- It confirms a closed CP finding's change is in the CP, and no open finding is past due on the demo clock.
- Its test rejects a finding due after the next cycle, a closed finding the CP does not show, and an architecture finding with no POA&M item.
