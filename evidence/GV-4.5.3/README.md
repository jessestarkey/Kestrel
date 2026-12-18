# GV-4.5.3: AI Regulatory Landscape Monitoring and Update Process

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-11, on the demo clock |
| Story | [GV-4.5](https://github.com/jessestarkey/Kestrel/issues/1437) |
| Issue | [#1440](https://github.com/jessestarkey/Kestrel/issues/1440) |
| Performed by | Jordan Ellery, PMO ISSE |
| Approved by | Configuration Control Board, [CCB-2027-135](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None |

## What Was Done

The PMO ISSE, Jordan Ellery, holds the AI regulatory watch. It runs each quarter in the same sitting as Regulatory Compliance Mapping's general watch, over DoD CIO, CDAO, NIST, OMB, and OWASP sources.

The first sitting set the baseline and screened DoDD 3000.09 out of scope, since no use case selects or engages targets. The mapping is re-run each year, and sooner when a use case becomes agentic, can affect a flight, or takes in personal data.

## Artifacts

| Artifact | Kind |
|---|---|
| [The watch and its log](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/regulatory.yaml) | Real, in this repository |
| [The AI Regulatory Mapping page](https://github.com/jessestarkey/Kestrel/wiki/AI-Regulatory-Mapping#the-watch) | Real, in this repository |

## How It Was Verified

- The regulatory mapping check fails if the watch has no named holder or has not sat within the last quarter. It recomputes each use case's scope from the inventory, and fails until the mapping is re-run when that scope changes.
