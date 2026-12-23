# AI-8.4.2: Retrieval Corpus Poisoning Detection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-8.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Priya Raman, ISSO, with Ingrid Solberg, ML Team lead |
| Approved by | [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-7(1) (partial) |

## What Was Done

The ingest job screens the text its chunker extracts, so content a style hid in the source is screened as the model would see it. It looks for embedded instructions, invisible characters, encoded runs, authority claims, a term repeated to dominate retrieval, and near duplicates across three or more reports.

A report with any flagged chunk is held out of the index whole and logged with its reason, and a Splunk detection sends it to the Data Team curator. Each indexed chunk carries a digest, and retrieval drops any chunk that no longer matches it.

## Artifacts

| Artifact | Kind |
|---|---|
| [The corpus register, with the screen settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/retrieval/corpora.yaml) | Real, in this repository |
| [The ingest job](https://github.com/jessestarkey/Kestrel/blob/main/infra/retrieval/ingest.py) | Real, in this repository |
| [The retrieval detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/retrieval.yaml) | Real, in this repository |
| [AISP Section 2, Retrieval corpora](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#2-model-selection-component-vetting-and-third-party-api-governance) | Real, in this repository |

## How It Was Verified

- [The retrieval test](https://github.com/jessestarkey/Kestrel/blob/main/infra/retrieval/test_retrieval.py) holds out six poisoned reports and three unadmitted ones, and admits a clean report.
- [The retrieval check](https://github.com/jessestarkey/Kestrel/blob/main/infra/retrieval/check.py) rule (5) requires every screen pattern to compile and every threshold to be set.
