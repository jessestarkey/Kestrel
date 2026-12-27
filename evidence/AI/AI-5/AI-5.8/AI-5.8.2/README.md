# AI-5.8.2: Model Card Review and Publication Workflow

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [AI-5.8](https://github.com/jessestarkey/Kestrel/issues/831) |
| Issue | [#833](https://github.com/jessestarkey/Kestrel/issues/833) |
| Performed by | ML Team, with the ISSO and the privacy officer |
| Approved by | Configuration Control Board, [CCB-2027-163](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-5 (partial) |

## What Was Done

Each version's card is reviewed by the model owner and an ISSO, Priya Raman, and by the privacy officer wherever the model's use cases touch personal data. That includes all three detection models today, since the raw collection can hold people.

A manual publish job refuses a card until the register records every required approval for its exact digest. It then attests the card to the model's artifact and attaches it as a referrer, so the card travels with the model. The offline package already carries it as its model-card member, and the Platform Team's publisher job copies it to Confluence.

A returned card is regenerated or rewritten and reviewed again under a new digest. No card has been generated yet.

## Artifacts

| Artifact | Kind |
|---|---|
| [The model card register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/model-cards.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_model_cards.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check_model_cards.py) | Real, in this repository |
| [The card generator](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/model_card.py) | Real, in this repository |
| The publish job in [the training template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/training.gitlab-ci.yml) | Real, in this repository |
| The Confluence pages for each model | Notional, would exist in a live system |

## How It Was Verified

- The test refuses publication of a card the register does not record, and of a person-detection card without the privacy officer's approval. The check fails a recorded publication that lacks a required approval or that a reviewer returned.
