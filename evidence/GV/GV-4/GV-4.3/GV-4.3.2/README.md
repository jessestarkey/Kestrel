# GV-4.3.2: Principle-to-Control Mapping

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-11-06, on the demo clock |
| Story | [GV-4.3](https://github.com/jessestarkey/Kestrel/issues/1428) |
| Issue | [#1430](https://github.com/jessestarkey/Kestrel/issues/1430) |
| Performed by | Jordan Ellery, PMO ISSE |
| Approved by | Configuration Control Board, [CCB-2027-148](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None |

## What Was Done

The PMO ISSE mapped each commitment to the SADD outcomes that enforce it. Seven commitments are fully enforced. Four rest partly or wholly on owned gaps.

Three gaps come from the AI regulatory mapping: human oversight, disparate performance, and disclosure. The mapping found a fourth. No SADD outcome marks a product as AI-assisted when it leaves KESTREL, so the AI marking commitment is an owned gap with the ML Team lead.

The mapping records a digest of the AI and GV-4 outcomes it was run against. A change to any of them fails the check until the mapping is re-run.

## Artifacts

| Artifact | Kind |
|---|---|
| [The mapping, in the policy register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/principles.yaml) | Real, in this repository |
| [The mapping table in Charter Section 3](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Governance-Charter#3-responsible-ai-policy-and-principles) | Real, in this repository |

## How It Was Verified

- [The principles check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_principles.py) fails when a commitment names an outcome the SADD does not hold, names neither an outcome nor a gap, or when the outcomes digest is stale. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check_principles.py) breaks each rule.
