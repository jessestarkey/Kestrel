# AI-8.4.1: Retrieval Corpus Access Control and Source Trust Boundary Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-8.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Priya Raman, ISSO, with Ingrid Solberg, ML Team lead |
| Approved by | [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-3 (partial) |

## What Was Done

The corpus register names the report index's sources and classifies each by who can write to it. KESTREL's own finished reports are trusted, IL6 releases are untrusted, and every other source value is held out with a reason. Wikis are never a corpus, since any member can edit them.

One ingest identity holds the only write role on the index, and one retrieval identity holds the only read role. Local keys and public access are off, and no person holds a data role.

Reclassification is event driven. A new source value, or a new feed into the report zone, fails the check until the register decides it.

## Artifacts

| Artifact | Kind |
|---|---|
| [The corpus register](https://github.com/jessestarkey/Kestrel/blob/main/infra/retrieval/corpora.yaml) | Real, in this repository |
| [The retrieval service](https://github.com/jessestarkey/Kestrel/blob/main/infra/retrieval/retrieve.py) | Real, in this repository |
| [The retrieval detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/retrieval.yaml) | Real, in this repository |
| [AISP Section 2, Retrieval corpora](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#2-model-selection-component-vetting-and-third-party-api-governance) | Real, in this repository |

## How It Was Verified

- [The retrieval check](https://github.com/jessestarkey/Kestrel/blob/main/infra/retrieval/check.py) ties the register to the attribute schema, the feeds, the cross domain flows, the private endpoints, and the enforcement paths. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/retrieval/test_check.py) refuses 19 broken copies.
- [The retrieval test](https://github.com/jessestarkey/Kestrel/blob/main/infra/retrieval/test_retrieval.py) confirms IL6 releases are indexed as untrusted and every passage reaches the prompt between the untrusted text markers.
