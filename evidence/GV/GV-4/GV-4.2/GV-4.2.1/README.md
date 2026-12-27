# GV-4.2.1: AI Program Architecture and Trust Zone Mapping

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-11-06, on the demo clock |
| Story | [GV-4.2](https://github.com/jessestarkey/Kestrel/issues/1424) |
| Issue | [#1425](https://github.com/jessestarkey/Kestrel/issues/1425) |
| Performed by | Jordan Ellery, PMO ISSE, with the ML Team |
| Approved by | Configuration Control Board, [CCB-2027-148](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None |

## What Was Done

The PMO ISSE composed one map of KESTREL's AI estate from the seven use cases' Threagile models, rather than drawing an eighth model by hand. The script reads each model's assets, trust boundaries, and data flows, and the use case inventory, and writes the estate file.

The map holds 7 use cases, 28 trust zones in 3 sites, 13 interfaces that cross a site or leave the boundary, and 9 assets more than one use case shares. The shared assets are where an estate-wide weakness would sit, so the ranking reads them directly.

The file carries a digest, and the assessment records the digest it was reviewed against. A change to any use case's threat model changes the digest, which forces a fresh review before the check passes.

## Artifacts

| Artifact | Kind |
|---|---|
| [The AI estate map](https://github.com/jessestarkey/Kestrel/blob/main/threat-models/ai-estate.yaml) | Real, in this repository |
| [The assessment script](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/ai_assessment.py) | Real, in this repository |
| [AI/ML Governance Charter Section 2](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Governance-Charter#2-program-level-ai-threat-assessment) | Real, in this repository |

## How It Was Verified

- [The assessment check](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/ai_assessment.py) fails when the estate file differs from what the models produce, when the reviewed digest is stale, or when the use cases differ from the inventory. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/test_ai_assessment.py) breaks each rule at least once.
- No outside delivery was needed, since every input is a KESTREL threat model.
