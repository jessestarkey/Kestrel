# AI-8.8.2: Inference Log PII Minimization/Retention Controls

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-8.8](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Ingrid Solberg, ML Team lead, with Mei Hartigan, privacy officer |
| Approved by | [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-12(1) (partial) |

## What Was Done

The inference privacy register names every record the serving path writes about an inference. Each names what personal elements it carries, why the privacy assessment needs them, and its DMP class.

No record keeps a prompt, a response, or a retrieved passage. The gateway logs no body, the logging library forbids prompt and completion fields, and drift summaries keep histograms rather than raw inputs.

Each record carries only elements the PIA's telemetry collection names. Security event logs follow DMP row 14, which Splunk implements as 12 months searchable and 30 months in the object lock.

The feedback path reads no logs, so retraining needs no full-fidelity log copy and no redacted copy is made.

Items to confirm on a live system:
- That the guard traces in Application Insights hold no response text at production load.

## Artifacts

| Artifact | Kind |
|---|---|
| [The inference privacy register](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/inference.yaml), serving-path records | Real, in this repository |
| [The inference privacy tool](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/inference.py), check | Real, in this repository |
| [The logging schema](https://github.com/jessestarkey/Kestrel/blob/main/infra/logging/schema.yaml), forbidden fields | Real, in this repository |
| [AISP Section 1](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#1-use-case-intake-and-privacy-requirements), personal information at inference | Real, in this repository |

## How It Was Verified

- The check compares each record's elements with the PIA, its class with the DMP, and Splunk's retention with the DMP's period.
- The test rejects a log keeping prompts, an element the PIA lacks, short retention, a gateway logging bodies, and a feedback path reading logs.
