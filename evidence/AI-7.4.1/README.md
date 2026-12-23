# AI-7.4.1: Feedback Submitter Identity/Provenance Authentication

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [AI-7.4](https://github.com/jessestarkey/Kestrel/issues/872) |
| Issue | [#873](https://github.com/jessestarkey/Kestrel/issues/873) |
| Performed by | ML Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-177](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-10(5) (partial) |

## What Was Done

The [feedback register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/feedback.yaml) names every class allowed to send retraining signal. Analyst corrections authenticate with the analyst's Entra ID token from the imagery or signals analyst bundle. IL6 corrections arrive only through the transfer gateway's workload identity with the release record it verified. Federated updates authenticate at the aggregator with each aircraft's program PKI device certificate, and each aircraft joins the client list when the fleet integrates.

Three decisions are explicit. KESTREL accepts no anonymous feedback, because every application that offers a correction requires sign-in. Implicit application signals, such as clicks or ratings, and logging pipelines feed no retraining. Corrections to canary or test traffic are refused.

The [ingest decision](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/feedback_ingest.py) admits a correction only when it is bound to an inference the log holds, for the same model version and zone, and for a person the same session. Each decision is a feedback record in the application log, a new class in the logging schema, and a new feedback endpoint entry in logging coverage.

For federated training, the aggregator uses Flower's FedTrimmedAvg and rejects any update whose norm exceeds the clip. Onboard training runs against a copy, so the certified model an aircraft runs never changes in flight.

Items to confirm on a live system:
- That the transfer gateway runs under a workload identity named transfer-gateway when it is built.
- That the analyst portal and workbench pass the inference ID and session hash with each correction.

## Artifacts

| Artifact | Kind |
|---|---|
| [The feedback register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/feedback.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_feedback.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_feedback.py) | Real, in this repository |
| [The ingest decision](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/feedback_ingest.py) | Real, in this repository |
| [The logging schema](https://github.com/jessestarkey/Kestrel/blob/main/infra/logging/schema.yaml), feedback class, and [logging coverage](https://github.com/jessestarkey/Kestrel/blob/main/infra/logging/coverage.yaml) | Real, in this repository |
| [AISP Section 6](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#6-training-infrastructure-configuration), feedback authentication | Real, in this repository |
| The feedback endpoint function apps and the transfer gateway identity | Notional, built with the endpoints in Phase 3 |

## How It Was Verified

- The test admits a sound analyst correction, a sound IL6 correction, and an update from a registered aircraft. It refuses 13 broken submissions, including an unauthenticated one, another session, another model version, a canary inference, and an unregistered aircraft.
- The check rejects 17 broken copies, including anonymous feedback routed to adjudication, an unknown bundle, plain federated averaging, and onboard training on the live model.
- Flower's FedTrimmedAvg, Krum, and Bulyan strategies were checked against Flower's strategy API reference.
