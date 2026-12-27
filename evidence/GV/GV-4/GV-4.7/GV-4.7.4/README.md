# GV-4.7.4: Assistant Accuracy Measurement

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-11-06, on the demo clock |
| Story | [GV-4.7](https://github.com/jessestarkey/Kestrel/issues/1662) |
| Issue | [#1666](https://github.com/jessestarkey/Kestrel/issues/1666) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-2027-148](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None |

## What Was Done

Each quarter the Security Team samples 50 triage summaries and checks them against the findings. A summary misses if it omits a material event or makes a wrong claim. The miss threshold is 5 percent, and the threshold for unsupported claims is 2 percent.

A breach withdraws the assistant until it is fixed. A model version change starts a fresh sample. The rates feed the AI/ML Governance Posture Report as Security assistant accuracy. The assistant is not yet in use, so the first sample falls in the first full quarter after it is.

## Artifacts

| Artifact | Kind |
|---|---|
| [The sample record](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/assistant-samples.yaml) | Real, in this repository |
| [The posture measures](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/posture.py) | Real, in this repository |
| Quarterly sample worksheets | Notional |

## How It Was Verified

- [The assistant check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_assistants.py) fails when a quarter in use has no sample, or when a sample is smaller than the plan. It also fails when the latest sample predates the model version, or when a breach does not withdraw the assistant. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check_assistants.py) breaks each rule.
- [The posture test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_posture.py) passes with the new measures.
