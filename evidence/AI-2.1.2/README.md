# AI-2.1.2: Statistical/Anomaly-Based Poisoning Detection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-2.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Data Team, with the ML Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-7(1) (partial) |

## What Was Done

The poisoning screen runs on each candidate corpus before a snapshot may include it. A Great Expectations suite checks schema, row count, and class shares, and Cleanlab Datalab scores every sample for label issues, outliers, and near duplicates.

The screen holds a sample scoring below its floor and a near-duplicate cluster spanning submitters or of five or more samples. It also holds an exact copy under another name, a class share that shifts more than the annotation audit's 0.10, and one submitter supplying over a quarter of a class's new samples. A failed suite holds the whole corpus rather than any single sample.

The training data template runs the screen, and Splunk raises each hold to the Data Team. The screen is probabilistic, so it is a floor, and the abuse scenarios test what it misses.

Items to confirm on a live system:
- The screen's floors against the first real corpora, owned by the Data Team, before the first Phase 2 training run. The Notional floors may need tuning against the label noise in real data.

## Artifacts

| Artifact | Kind |
|---|---|
| [The poisoning screen](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/poison_screen.py) | Real, in this repository |
| [The Datalab wrapper](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/datalab_issues.py) | Real, in this repository |
| [The training data template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/training-data.gitlab-ci.yml) | Real, in this repository |
| [The training data detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/training-data.yaml) | Real, in this repository |
| Screen results on real corpora | Notional, would exist in a live system |

## How It Was Verified

- [The screen test](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/test_poison_screen.py) passes a clean corpus and holds each of six signatures, holds the whole corpus on a failed suite or short results, and refuses a snapshot while a sample is held.
- Cleanlab facts come from its documentation: Datalab's find_issues takes predicted probabilities and features, and get_issues returns a score from 0 to 1 per issue type, where lower is worse.
