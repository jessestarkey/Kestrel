# AI-8.4.4: Embedding Inversion Resistance Testing

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-8.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Ingrid Solberg, ML Team lead, with Mission Team 1 |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

The inversion register tests every retrieval index each year, and whenever its embedding model or version changes. Today that is the report index, built with text-embedding-ada-002. The attempts run on a twin index in Mission Team 1 Dev/Test, built from 500 sampled chunks, so no production vector leaves the team.

Three attacks run. Vec2Text's pretrained corrector covers ada-002, and an inverter trained on the sample covers any model without one, so a model change never skips the test. A nearest-neighbor membership attack tells which reports the index holds.

The scoring script counts a chunk as exposed when its rebuilt text shares half its tokens with the source, or gives back a marking, grid reference, or identifier. It keeps no rebuilt text in the result. If 5% of chunks are exposed, or membership reaches an AUC of 0.6, the index is handled at its sources' classification.

The report index is handled at CUI, its reports' level. Only the PMO ISSE with the ISSM may lower it, and only on a result below both limits. A recovered marking goes to IRP Section 3. No test has run yet, since the first follows the analyst assistant's certification.

## Artifacts

| Artifact | Kind |
|---|---|
| [The inversion register](https://github.com/jessestarkey/Kestrel/blob/main/infra/retrieval/inversion.yaml) | Real, in this repository |
| [The scoring script](https://github.com/jessestarkey/Kestrel/blob/main/infra/retrieval/inversion.py) | Real, in this repository |
| [AISP Section 2, Embedding inversion](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#2-model-selection-component-vetting-and-third-party-api-governance) | Real, in this repository |
| The twin index and the trained inverter | Notional, would exist in a live system |

## How It Was Verified

- [The inversion test](https://github.com/jessestarkey/Kestrel/blob/main/infra/retrieval/test_inversion.py) checks token F1, identifier recovery, and the membership AUC on known values, and the handling decision at each limit.
- [The inversion check](https://github.com/jessestarkey/Kestrel/blob/main/infra/retrieval/check_inversion.py) holds the register to the corpora register, the model register, the privacy suite, and the AISP. The same test refuses 13 broken copies, including an index lowered with no result.
