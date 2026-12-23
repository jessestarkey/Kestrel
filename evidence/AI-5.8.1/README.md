# AI-5.8.1: Automated Model Card Generation from Validation/Test Artifacts

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [AI-5.8](https://github.com/jessestarkey/Kestrel/issues/831) |
| Issue | [#832](https://github.com/jessestarkey/Kestrel/issues/832) |
| Performed by | ML Team, on Platform Team tooling |
| Approved by | Configuration Control Board, [CCB-2027-163](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-5 (partial) |

## What Was Done

A card generator now builds each candidate's model card from the run record, the AI-BOM, the robustness results, and the gate's decision. The tested conditions, attack results, and lineage come only from that evidence. A condition below its target becomes a stated limit, and each shortfall becomes a failure mode found in testing.

The reviewed half comes from the model card register, under its own heading. Each first-party model has its intended use, unfit uses, considerations, known failure modes, and retraining envelope there. Each known failure mode names the suite attacks or conditions that test it, and the envelope's data sources must be approved catalog datasets.

The training template's card job runs on every signed candidate. No candidate has been signed yet.

## Artifacts

| Artifact | Kind |
|---|---|
| [The card generator](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/model_card.py) | Real, in this repository |
| [The model card register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/model-cards.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_model_cards.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check_model_cards.py) | Real, in this repository |
| The card job in [the training template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/training.gitlab-ci.yml) | Real, in this repository |
| [AISP Section 3](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#3-robustness-requirements-and-cyber-te-methodology) | Real, in this repository |

## How It Was Verified

- The test generates a card from a notional run and shows the tested conditions, limits, and failure modes come from the evidence, and the reviewed half from the register.
- The check fails a model with no card, a failure mode tested by nothing, and an envelope naming a dataset the model is not approved for.
