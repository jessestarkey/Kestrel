# AI-5.4.2: Poisoning Detection Control Validation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-5.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Ingrid Solberg, ML Team lead, with the Data Team lead |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-11 (partial) |

## What Was Done

After each yearly sweep, and on any change to the screen's floors or thresholds, every seeded corpus runs through the poisoning screen unchanged. The screen is the same one that judges every real corpus, so the measured floor is the floor the pipeline actually has.

The sweep script reads each corpus's manifest of seeded samples beside the screen's result. A rate counts as caught when the screen holds the corpus and flags at least half the seeded samples. The detection floor is the lowest rate from which every higher rate is caught, so a dip at a higher rate resets it.

The script then compares each attack's floor with the rate at which the model became backdoored. An attack that backdoors a model below the floor is a gap, which waits for a risk register entry. The robustness check fails any recorded gap without one, so the residual risk carries a number.

No sweep has run yet, so no floor has been measured. The test already shows why this matters. Seeds relabeled across many submitters pass the screen's class-share rule even at 5%, while the same seeds from one account are caught.

## Artifacts

| Artifact | Kind |
|---|---|
| [The robustness register's screen validation](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/robustness.yaml) | Real, in this repository |
| [The sweep script's floor and report commands](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/poisoning_sweep.py) | Real, in this repository |
| [The poisoning screen](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/poison_screen.py), unchanged | Real, in this repository |
| [AISP Section 3, Poisoning screen validation](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#3-robustness-requirements-and-cyber-te-methodology) | Real, in this repository |

## How It Was Verified

- [The sweep's test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_poisoning_sweep.py) runs the real screen on seeded invented corpora, finds no floor for spread seeds and a 5% floor for single-submitter seeds, and names the resulting gap.
- [The robustness check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_robustness.py) fails a validation that runs another screen, a sweep that skipped an attack, and a gap kept out of the risk register.
