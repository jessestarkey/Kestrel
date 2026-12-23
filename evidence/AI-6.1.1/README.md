# AI-6.1.1: Validation Report Completeness/Accuracy Review

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-6.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (PMO ISSE) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-11(3) (partial), SA-11(7) (partial) |

## What Was Done

Every candidate that reaches Certification to Field now gets a record in the [certification register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/certification.yaml). Its validation report is reviewed by the PMO ISSE, or by the government AI test lead in their absence.

The [certification gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/certification_gate.py) runs the mechanical half of the review in four steps. First, it confirms the report describes this candidate's model, version, artifact, and use cases. Second, it derives the required test classes from the robustness, jailbreak, and injection registers rather than from the report. A class the report leaves out is therefore a failure, and a trained model's figures must come from an evaluation partition. Third, it compares the thresholds the report applied with the robustness register's at the candidate's level. Fourth, it traces a sample of figures, at least three a class or a tenth of them, to the stored artifacts by digest.

The sample is drawn from the report's own digest, so the team that produced it cannot choose which figures are traced. Any fault returns the report to its producer. The validation-review job in the new certification template runs the step on each tagged candidate.

No candidate has entered the gate, so no report has been reviewed and no result is recorded.

## Artifacts

| Artifact | Kind |
|---|---|
| [The certification register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/certification.yaml), validation review rules | Real, in this repository |
| [The certification gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/certification_gate.py), review step | Real, in this repository |
| [The certification template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/certification.gitlab-ci.yml), validation-review job | Real, in this repository |
| [The check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_certification.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check_certification.py) | Real, in this repository |
| [AISP Section 7](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#7-deployment-risk-and-optimization-governance), validation report review | Real, in this repository |
| Each candidate's consolidated validation report and the artifacts behind it | Notional, after the first candidate |

## How It Was Verified

- The test builds a notional report, dated in 2099, whose every figure is traced, and the review passes it.
- The review rejects a report for another version, one that leaves out a class, and a source named without a digest. It also rejects figures from a training snapshot, thresholds looser than the baseline, and a figure that differs from its source.
- The check holds the review's partitions to the evaluation environment in `infra/pipeline/retraining.yaml`, and fails a trace of no figures.
