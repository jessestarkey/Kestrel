# AI-8.1.2: Rate-Based Extraction Abuse Alerting and Throttling

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-8.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Ingrid Solberg, ML Team lead, with Kendra Voss, ISSO |
| Approved by | [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4(7) (partial) |

## What Was Done

The gateway scores each detection caller on its own, over fifteen-minute windows, by the share of its calls that land near the decision threshold. From 200 calls, a share above 35 percent reduces the caller's responses to labels and coarse scores. Above 55 percent throttles it to 30 calls a minute, and above 75 percent suspends it for an hour.

No analyst acts before any of these steps. Each model version also carries a lifetime call budget for each caller that never renews, so a slow extraction still runs out.

Every level change is written to the gateway trace, and a Splunk detection reports each automatic response to the Security Team for review.

## Artifacts

| Artifact | Kind |
|---|---|
| [The AI gateway register, with the extraction thresholds](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ai-gateway.yaml) | Real, in this repository |
| [The gateway model policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/ai-gateway/policies/model.xml.tftpl) | Real, in this repository |
| [The extraction detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/model-extraction.yaml) | Real, in this repository |
| [AISP Section 2, Extraction abuse](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#2-model-selection-component-vetting-and-third-party-api-governance) | Real, in this repository |

## How It Was Verified

- [The AI gateway check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_ai_gateway.py) rule (8) requires rising thresholds, a minimum sample, a suspension, and a lifetime budget for every class. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_ai_gateway.py) refuses broken copies, including a lifetime budget that renews daily.
- The OpenTofu tests in the gateway root confirm the detection API suspends, throttles, reduces detail, and keeps a non-renewing quota, and that the chat API carries none of it.
