# AI-6.2.2: Model Card Sign-Off for Deployment Gate

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [AI-6.2](https://github.com/jessestarkey/Kestrel/issues/838) |
| Issue | [#840](https://github.com/jessestarkey/Kestrel/issues/840) |
| Performed by | Program Office (PMO ISSE) |
| Approved by | Configuration Control Board, [CCB-2027-177](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-5 (partial) |

## What Was Done

Each card version entry now carries the PMO ISSE's certification decision, accepted or rejected, with the reviewer, the date, the card digest, the reasons, and the conditions. A rejection must state its reasons, and only a published card may be accepted.

The registration job is the gate. For a first-party model, card_review.py's certifiable step runs before register_model.py and refuses the version unless an accepted decision exists for this card's digest. A card edited after acceptance has a new digest, so it is reviewed again. The step writes the digest and the conditions into the certification record, and register_model.py now refuses a first-party version without that digest and copies both onto the inventory entry.

Each caveat on an acceptance becomes a condition on the version's entry, and the check fails an entry missing one. An accepted version whose card has not reached every environment it serves within 14 days is flagged. No card has been accepted yet.

## Artifacts

| Artifact | Kind |
|---|---|
| [The model card register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/model-cards.yaml), certification decisions | Real, in this repository |
| [The card review script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/card_review.py), certifiable step | Real, in this repository |
| [The registration job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/inventory-registration.gitlab-ci.yml) and [register_model.py](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/register_model.py) | Real, in this repository |
| [AISP Section 3](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#3-robustness-requirements-and-cyber-te-methodology), card sign-off | Real, in this repository |

## How It Was Verified

- The test passes an accepted card with its conditions, and blocks a version with no card record, a card edited after acceptance, and a rejected card.
- The check fails an acceptance by someone other than a certification reviewer, a rejection with no reasons, and an accepted card that is not the version's. It also fails an inventory entry missing a condition, and a card that never reached its environment.
- The registration script's test and the model record check both refuse a first-party version with no accepted card digest.
