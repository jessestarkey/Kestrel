# AI-1.4.3: Fast-Track Suspension and Removal

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-11, on the demo clock |
| Story | [AI-1.4](https://github.com/jessestarkey/Kestrel/issues/704) |
| Issue | [#707](https://github.com/jessestarkey/Kestrel/issues/707) |
| Performed by | Ingrid Solberg, ML Team lead, with the ISSO |
| Approved by | Configuration Control Board, [CCB-2027-135](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-15 (partial) |

## What Was Done

The catalog now carries a fast-track suspension procedure. A confirmed critical or high CVE, maintainer abandonment, or a supply chain compromise suspends an item at once. The ML Team lead suspends it, and the ISSO confirms within 24 hours.

Before removal is final, a new script names every model, use case, and model version that relies on the item. It reads the catalog, the use case inventory, and the registry's AI-BOMs. The enforcement point for each category is written down and updated within 24 hours.

A tabletop drill suspended ONNX Runtime. The worksheet named both detection models and their two use cases. No model version is in the registry yet, so no AI-BOM was searched.

## Artifacts

| Artifact | Kind |
|---|---|
| [The suspension script](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/suspend.py) | Real, in this repository |
| [The drill worksheet](https://github.com/jessestarkey/Kestrel/blob/main/evidence/AI/AI-1/AI-1.4/AI-1.4.3/drill-onnxruntime.md) | Real, in this repository |
| [The suspension procedure in the catalog](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/catalog.yaml) | Real, in this repository |
| The Artifactory allow-list change | Notional, would exist in a live system |

## How It Was Verified

- [The suspension test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_suspend.py) proves the script names every affected model and use case, finds the model version whose AI-BOM names the item, and refuses unlisted grounds.
- The catalog check fails if a suspension rests on unlisted grounds or was confirmed late, if a category has no enforcement step, or if a drill names no worksheet.
