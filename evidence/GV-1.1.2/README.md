# GV-1.1.2: Policy-to-Control Mapping

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [GV-1.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | PMO ISSE, Jordan Ellery |
| Approved by | Program manager, who signed the policy |
| Controls supported | AC-1 (partial), AT-1 (partial), AU-1 (partial), CA-1 (partial), CM-1 (partial), CP-1 (partial), IA-1 (partial), IR-1 (partial), MA-1 (partial), MP-1 (partial), PL-1 (partial), RA-1 (partial), SA-1 (partial), SC-1 (partial), SI-1 (partial), SR-1 (partial) |

## What Was Done

The PMO ISSE wrote one policy statement for each of the 20 control families in the SCTM, and named the documents that hold each family's procedures. Eighteen statements are KESTREL's own. The PE and PS families are held outside KESTREL by the parent organization's enterprise policy, through the PSO, and the SCTM shows both as inherited.

The mapping cites the SCTM rather than restating its controls. A check reads the SCTM's policy and procedures row for each family and fails when the two name different documents. It found that the PL-1 row did not name the Governance Program Charter, which holds the rules of behavior, and the row was corrected. Every policy and procedures row now records the policy as issued.

## Artifacts

| Artifact | Kind |
|---|---|
| [The KESTREL System Security Policy](https://github.com/jessestarkey/Kestrel/wiki/System-Security-Policy), generated from [`framework.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/framework.yaml) | Real, in this repository |
| [The policy framework check](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/check.py), [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/test_check.py), and [the page generator](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/wiki.py) | Real, in this repository |
| [The Governance Program Charter](https://github.com/jessestarkey/Kestrel/wiki/Governance-Program-Charter), Section 1 | Real, in this repository |
| [The SCTM](https://github.com/jessestarkey/Kestrel/blob/main/docs/05-sctm/index.md), with its policy and procedures rows | Real, in this repository |

## How It Was Verified

- The check fails when a family in the SCTM has no statement, which is how a retailoring of the control set surfaces the policy that must change.
- It fails when a statement names a document the SCTM row does not, or holds a family outside KESTREL that the SCTM shows KESTREL implementing.
- Its test includes a copy of the SCTM with a new family added and one with a row that stops naming its plan, and rejects both.
