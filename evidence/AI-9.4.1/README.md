# AI-9.4.1: Production Query/Usage Pattern Abuse Monitoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-9.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Kendra Voss, ISSO, with Ingrid Solberg, ML Team lead |
| Approved by | [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4(16) (partial) |

## What Was Done

The abuse monitoring register names the five serving-layer detectors whose verdicts are combined: input validation, quotas, extraction scoring, content filtering, and the output guard.

Splunk gathers each verdict as the detector wrote it, keyed to the calling principal and its owning team, and never re-scores one. A caller just under each detector's threshold therefore shows up in the combined view.

The verdicts come from the gateway log and the transformer's input-rejected record already collected, so no source was added.

Items to confirm on a live system:
- That the content filter refusal shows as backend status 400 on the chat API in the gateway log.

## Artifacts

| Artifact | Kind |
|---|---|
| [The abuse monitoring register](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/ai-abuse.yaml), detectors and keys | Real, in this repository |
| [The abuse detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/ai-abuse.yaml) | Real, in this repository |
| [The abuse check](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/check_ai_abuse.py) | Real, in this repository |
| [AISP Section 7](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#7-deployment-risk-and-optimization-governance), production abuse monitoring | Real, in this repository |

## How It Was Verified

- The check confirms every detector's marker is one the gateway policy or log writes, and that every detection reads all five verdicts.
- The test rejects fifteen broken copies.
