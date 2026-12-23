# AI-8.8.1: Input-Side PII Detection and Redaction

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-8.8](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Ingrid Solberg, ML Team lead, with Mei Hartigan, privacy officer |
| Approved by | [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-19 (partial), SI-19(4) (partial) |

## What Was Done

Each gateway principal's inputs are mapped to a category of the privacy baseline in the inference privacy register. Text a person types, such as an analyst's question or a developer's instruction, takes the training-text technique, Presidio removal and masking.

The AI gateway sends those requests through the output guard's redact path as its last inbound step, after the limits, so a refused call costs no screening. A request the guard cannot screen is refused with a 503, never sent on.

Retrieved reports, mission plans, alert fields, and code carry no technique. The triage use case keeps account names under requirement 9.

The baseline has no inference category yet, so the register asks the privacy officer to add one at its next revision. Two residuals go to the ISSM as risk acceptance requests.

Items to confirm on a live system:
- That Presidio's recognizers reach the DoD ID number pattern at production load.
- That the privacy officer adds an inference category at the baseline's next revision.

## Artifacts

| Artifact | Kind |
|---|---|
| [The inference privacy register](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/inference.yaml), principals and inputs | Real, in this repository |
| [The inference privacy tool](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/inference.py), redact and check | Real, in this repository |
| [The AI gateway model policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/ai-gateway/policies/model.xml.tftpl), inbound screening | Real, in this repository |
| [AISP Section 1](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#1-use-case-intake-and-privacy-requirements), personal information at inference | Real, in this repository |
| The guard's redact service with Presidio | Notional |

## How It Was Verified

- The check holds every admitted principal to a baseline category whose technique matches how it is applied. The test rejects eighteen broken copies.
- The test confirms redaction reaches only the user messages on chat and the input on embedding, and leaves the request body unchanged.
- The OpenTofu test confirms the screening runs for the three typed-text callers and refuses when the guard does not answer.
- Presidio's analyzer and anonymizer request forms were checked against its documentation.
