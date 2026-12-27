# AI-10.1.1: AISP Development and Authoring

> **Notional system.** KESTREL is fictional, and so are the people named here. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-17, on the demo clock |
| Story | [AI-10.1](https://github.com/jessestarkey/Kestrel/issues/956) |
| Issue | [#957](https://github.com/jessestarkey/Kestrel/issues/957) |
| Performed by | Ingrid Solberg, ML Team lead, with the mission teams and Jordan Ellery, PMO ISSE |
| Approved by | The Configuration Control Board |
| Controls supported | None of its own, since the SA-15 (partial) claim rests on the periodic review in Phase 2 |

## What Was Done

The ML Team completed the AISP, which gathers the program's AI standards into one plan. It covers use case intake, model selection and the component catalog, robustness thresholds and the test method, AI threat modeling, the OT-adjacent assessment, training infrastructure, certification scoring, disposal, and agent memory. The mission teams wrote their use case rows, and the PMO ISSE wrote the test method in Section 3.

Before approval, the plan's use case table was compared with the inventory. Imagery sanitizing's criteria said a person reviews its output, but the plan records its oversight as autonomous, since it blurs imagery with no one checking each frame. The inventory and its intake record were corrected to match, and its tier stays High.

## Artifacts

| Artifact | Kind |
|---|---|
| [The AI/ML Security Plan](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan), version 1.0 | Real, in this repository |
| [The use case inventory](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/use-cases.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check.py) | Real, in this repository |

## How It Was Verified

- The inventory check confirms every use case's tier still matches its criteria after the correction, and the intake check confirms the intake record proposes the same tier.
- The plan's Section 1 is held to the intake request by the intake check, which fails if its fields or questions differ.
