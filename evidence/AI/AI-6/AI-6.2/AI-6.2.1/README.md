# AI-6.2.1: Model Card Certification-Gate Review

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [AI-6.2](https://github.com/jessestarkey/Kestrel/issues/838) |
| Issue | [#839](https://github.com/jessestarkey/Kestrel/issues/839) |
| Performed by | Program Office (PMO ISSE) |
| Approved by | Configuration Control Board, [CCB-2027-177](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-5 (partial) |

## What Was Done

The model card register now holds the certification review. The PMO ISSE reviews each candidate's card, with the government AI test lead as backup, against six criteria. The card must describe this candidate, carry every required section, and disclose every shortfall, note, and limit in its evidence and every failure mode the red team found. It must also tell an operator when to stop trusting the model, and state the data an operator has to act on.

The [card review script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/card_review.py) applies the mechanical part. It returns a card whose artifact or run is not the candidate's, so a card carried forward from a prior version is caught. It also returns a card missing a required section, one that omits a shortfall or note the gate recorded, or one whose tested conditions differ from the results file. Finally, it returns a card whose known failure modes name a test this candidate never ran.

The reviewer then reads the authored sections against the validation report and the red team findings, which no script can judge. No candidate has been signed, so no card has been reviewed yet.

## Artifacts

| Artifact | Kind |
|---|---|
| [The model card register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/model-cards.yaml), certification review | Real, in this repository |
| [The card review script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/card_review.py) | Real, in this repository |
| [The model card check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_model_cards.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check_model_cards.py) | Real, in this repository |
| [AISP Section 3](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#3-robustness-requirements-and-cyber-te-methodology), card review at certification | Real, in this repository |

## How It Was Verified

- The test generates a faithful card from a notional run and finds no fault. It then returns a card for another artifact, a card hiding a shortfall, a card missing its out-of-scope uses, and a card claiming a test the candidate never ran.
- The check fails a review that drops the backup reviewer or the out-of-scope section.
