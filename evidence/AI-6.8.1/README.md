# AI-6.8.1: Approved Optimization Technique Catalog

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-6.8](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | ML Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-15 (partial) |

## What Was Done

The approved techniques now live in the [optimization register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/optimization.yaml), and the [AISP appendix](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#appendix-reference-catalogs) lists them by ID. Post-training static 8-bit quantization uses ONNX Runtime's quantize_static in QDQ format with MinMax or Entropy calibration. Structured channel pruning uses PyTorch's ln_structured before export, or the manufacturer's tools. Distillation is not approved, since a distilled model is a new architecture through full intake.

Each technique gives its trade-offs for each modality it touches, its quality risks, its security implications, and the classes it re-tests. An unlisted technique needs the ISSO's and the review board's approval. The ML lead and an ISSO held the first review under the register, and the next falls due on 2029-12-14. Changes reach the ML Team through Role-Based Specialized Training.

The review found that the AISP named ONNX Runtime as a pruning tool. ONNX Runtime's documentation describes quantization only, so the catalog now names PyTorch for pruning.

## Artifacts

| Artifact | Kind |
|---|---|
| [The optimization register, catalog and review](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/optimization.yaml) | Real, in this repository |
| [The optimization check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_optimization.py) | Real, in this repository |
| [AISP appendix](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#appendix-reference-catalogs), the catalog | Real, in this repository |
| The catalog's Confluence page | Notional |

## How It Was Verified

- The check holds the appendix to the approved IDs, fails an appendix naming ONNX Runtime for pruning, and fails an overdue review.
- Its test rejects a technique for a vendor model, a missing signals trade-off, and a re-test no trained model takes.
- ONNX Runtime's quantization page names quantize_static, the QDQ format, and the MinMax, Entropy, and Percentile calibration methods, and describes no pruning. PyTorch documents torch.nn.utils.prune.ln_structured as channel pruning by Ln norm.
