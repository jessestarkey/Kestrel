# GV-2.1.1: Policy Drafting/Authoring Workflow

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-06-30, on the demo clock |
| Story | [GV-2.1](https://github.com/jessestarkey/Kestrel/issues/1374) |
| Issue | [#1375](https://github.com/jessestarkey/Kestrel/issues/1375) |
| Performed by | Marcus Oyelaran, ISSM, with Jordan Ellery, PMO ISSE |
| Approved by | Program manager, for the charter's Section 1, recorded in [CCB-2027-118](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since the outcome's PM-1 claim rests on its review and publication activities |

## What Was Done

The ISSM set the workflow every KESTREL document follows from first draft to approval. The workflow lives in the policy framework file, beside the tiers and the document register it depends on. It has three parts. First, the author is the document's owner, as the register names. Second, each tier has a template. The policy takes one statement per control family, and a standard takes the SABER template for its plan type. A procedure takes the step, owner, and evidence form of its parent standard. Third, every team the document names contributes, and the draft completes three coordination steps in order. Each contributing team's lead concurs, the PMO ISSE confirms the control mapping against the SCTM, and the ISSM reviews the draft before it goes for approval.

The Governance Program Charter's Section 1 states the same workflow, and the policy framework check holds the two together. The check fails when a tier has no template, or when the charter omits a coordination step the file names. The workflow adds the PMO ISSE's mapping step to what the charter said before, since the policy-to-control mapping (GV-1.1.2) is only kept true if each new draft is checked against the SCTM.

## Artifacts

| Artifact | Kind |
|---|---|
| [`framework.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/framework.yaml), its `lifecycle.drafting` block | Real, in this repository |
| [The policy framework check](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/check.py), rule (6), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/test_check.py) | Real, in this repository |
| [The Governance Program Charter](https://github.com/jessestarkey/Kestrel/wiki/Governance-Program-Charter), Section 1, Drafting | Real, in this repository |
| Each draft's concurrences and review in Confluence | Notional |

## How It Was Verified

- The check passes on the committed framework and charter.
- Its test rejects a framework with no procedure template, and one that adds a coordination step the charter does not state.
