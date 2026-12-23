# AI-8.4.3: Source-Document-to-Embedding Access Control Preservation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-8.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Priya Raman, ISSO, with Ingrid Solberg, ML Team lead |
| Approved by | [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-16(3) (partial) |

## What Was Done

Each chunk copies every required label of its source report, with its provenance and source, into a filterable field of the index. The ingest job also derives the dissemination control and the nations a REL TO names.

Before the query runs, the retrieval service builds a filter from the analyst's eligibility, citizenship, affiliation, team, and vendor rights, mirroring the data access policy. The decision service still checks each result, and a chunk it denies is dropped and logged as filter drift.

A label change re-indexes its report's chunks within the hour.

## Artifacts

| Artifact | Kind |
|---|---|
| [The corpus register, with the label fields](https://github.com/jessestarkey/Kestrel/blob/main/infra/retrieval/corpora.yaml) | Real, in this repository |
| [The index definition](https://github.com/jessestarkey/Kestrel/blob/main/infra/retrieval/report-index.json) | Real, in this repository |
| [The ingest job](https://github.com/jessestarkey/Kestrel/blob/main/infra/retrieval/ingest.py) | Real, in this repository |
| [The retrieval service](https://github.com/jessestarkey/Kestrel/blob/main/infra/retrieval/retrieve.py) | Real, in this repository |
| [AISP Section 2, Retrieval corpora](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#2-model-selection-component-vetting-and-third-party-api-governance) | Real, in this repository |

## How It Was Verified

- [The retrieval test](https://github.com/jessestarkey/Kestrel/blob/main/infra/retrieval/test_retrieval.py) compares the filter with the policy's read rules on 3,888 subject and record pairs and finds no difference.
- [The retrieval check](https://github.com/jessestarkey/Kestrel/blob/main/infra/retrieval/check.py) rule (4) requires every label to be copied to its schema attribute and filterable in the index.
