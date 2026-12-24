# AI-8.11.2: Model Watermarking for Provenance/Theft Attribution

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-8.11](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Ingrid Solberg, ML Team lead, with Fleet Operations |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

The watermark register marks every model that runs on an aircraft, which today is the onboard detection model. Each version is marked per recipient before Certification to Field, so the certified artifact is the marked one. The fleet is one recipient, and each partner or subcontractor release becomes its own once the review board approves it.

The mark is an output-space trigger set: 100 keyed inputs per recipient, each trained to a chosen label in the final fine-tuning pass. A weight-space mark in the low bits would not survive the 8-bit quantization every edge model goes through. The watermark script derives each set from an HMAC of the version and recipient under a key only the release runner reads.

A release is issued only when the mark survives quantization, fine-tuning, distillation, and pruning, and costs at most half a point of clean accuracy. Paraphrase is recorded as not applicable, since KESTREL releases no generative model. A recovered copy is attributed only when one recipient's triggers match at 80% or more, every other stays at 20% or less, and the binomial tail rules out chance.

No edge model has been certified, so no release is issued. The check fails a certified edge version with no release.

## Artifacts

| Artifact | Kind |
|---|---|
| [The watermark and release register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/watermarks.yaml) | Real, in this repository |
| [The watermark script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/watermark.py) | Real, in this repository |
| [AISP Section 7, Model watermarking](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#7-deployment-risk-and-optimization-governance) | Real, in this repository |
| The watermark key in ML Dev/Test's Key Vault and the marked edge versions | Notional, would exist in a live system |

## How It Was Verified

- [The script's test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_watermark.py) shows repeatable trigger sets that differ by recipient, version, and key. It refuses six bad releases and attributes only a single strong match beyond chance.
- [The watermark check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_watermarks.py) holds the register to the onboard model register, the model inventory, the board's decisions, the certification register, and the AISP. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_watermarks.py) refuses 15 broken copies.
