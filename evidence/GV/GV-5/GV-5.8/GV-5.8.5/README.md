# GV-5.8.5: Model Assessment Evidence Annex

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2030-05-31, on the demo clock |
| Story | [GV-5.8](https://github.com/jessestarkey/Kestrel/issues/1477) |
| Issue | [#1482](https://github.com/jessestarkey/Kestrel/issues/1482) |
| Performed by | Ingrid Solberg, ML lead, with Jordan Ellery, PMO ISSE |
| Approved by | Configuration Control Board, [CCB-2027-201](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

The ML lead compiled the [model evidence annex](model-annex.md) on 2030-04-10, meeting milestone 1 of POAM-2030-002. It holds one row for each of the seven AI use cases: its AI Cyber T&E Plan and results, its validation report, its model card, its red team sign-off, and its risk acceptances. It draws on the SCA's AI testing results of 2030-01-07 to 2030-01-25.

No use case is certified, so every row shows what exists and what is missing. Every use case stays out of operational use until Certification to Field certifies it and its full annex replaces its row. The annex also records two changes since the SCA tested: JBF-2029-001 is fixed and awaiting validation, and ACC-2028-006 expired on 2030-03-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The model evidence annex](model-annex.md) | Real, in this repository |
| [The AI Cyber T&E Plans page](https://github.com/jessestarkey/Kestrel/wiki/AI-Cyber-T-and-E-Plans) | Real, in this repository |
| The annex as uploaded to eMASS | Notional |

## How It Was Verified

`python tools/authorization/package.py --check` passes, with the annex packaged and answering requirement R13. `python tools/poam/check.py` accepts milestone 1 of POAM-2030-002 as done on 2030-04-10.
