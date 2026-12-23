# AI-9.8.1: Model Disposal Policy and Vendor Coordination Requirements

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-9.8](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Ingrid Solberg, ML Team lead, with Samuel Okafor, program legal counsel |
| Approved by | [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SR-12 (partial) |

## What Was Done

The disposal register sets the method for each asset class a fielded model accumulates, from the DMP's method list. Weights are deleted, each aircraft's content key is zeroized, and keys are zeroized unless shared.

Inference logs keep their DMP period, and the model card, AI-BOM, and certification record are archived with the certification evidence. A row also names the IL6 enclave owner's part for copies above CUI.

Clause KC-91 now requires the provider to confirm deletion of a retired deployment in writing within 30 days. It is added to the Azure Government contract by modification.

Items to confirm on a live system:
- That Microsoft accepts the KC-91 contract modification.

## Artifacts

| Artifact | Kind |
|---|---|
| [The disposal register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/disposal.yaml), policy and vendor terms | Real, in this repository |
| [The contract clause library](https://github.com/jessestarkey/Kestrel/blob/main/tools/contracts/clauses.yaml), KC-91 | Real, in this repository |
| [AISP Section 8](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#8-model-disposal) | Real, in this repository |
| [The deletion terms delivery](delivery-deletion-terms.md) | Notional |
| [The IL6 retirement notice delivery](delivery-il6-retirement-notice.md) | Notional |

## How It Was Verified

- The check confirms every asset class has a DMP method, logs are never shortened, and the clause is a specific deletion confirmation clause.
- The test rejects broken copies of the policy and the vendor terms.
