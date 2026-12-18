# AP-5.11.1: Automated Evidence Artifact Collection and Control Tagging

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-11, on the demo clock |
| Story | [AP-5.11](https://github.com/jessestarkey/Kestrel/issues/677) |
| Issue | [#678](https://github.com/jessestarkey/Kestrel/issues/678) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-137](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CA-7(6) (partial) |

## What Was Done

The pipeline now files its own evidence in the program evidence repository as each artifact is produced. This extends the existing evidence system rather than adding a second store.

- **The register.** [`pipeline.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/evidence/pipeline.yaml) names ten artifact types that the pipeline produces. Each has the job that writes it, the template that defines that job, its file, and the activity whose work it records. The types are the scans, the SBOM, the provenance statement, the STIG results, the release decision, the release manifest, and the runtime audit.
- **Collection.** A [collection template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/evidence-collection.gitlab-ci.yml) runs [`collect.py`](https://github.com/jessestarkey/Kestrel/blob/main/tools/evidence/collect.py) last in each release pipeline and after each night's runtime audit. It fetches each artifact from the job that wrote it and files it under the release's tag or the day's date.
- **Tagging.** Each artifact carries its activity, outcome, and controls, with the release, environment, pipeline, production time, and SHA-384 hash. The controls come from the outcome's claims in the SADD, so no one tags by hand.
- **No gaps.** A release pipeline missing a job the register names fails the collection.
- **The grant.** The release runner's identity now also holds the append role on the repository's container, which adds and reads but never deletes. The workload register, its check, and the repository's OpenTofu test changed with it.

ASP Section 6 now states the collection, its tags, and its refusal rule.

## Artifacts

| Artifact | Kind |
|---|---|
| [The pipeline evidence register](https://github.com/jessestarkey/Kestrel/blob/main/tools/evidence/pipeline.yaml), [the collector](https://github.com/jessestarkey/Kestrel/blob/main/tools/evidence/collect.py), and [the register's check](https://github.com/jessestarkey/Kestrel/blob/main/tools/evidence/check_pipeline.py) | Real, in this repository |
| [The collection template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/evidence-collection.gitlab-ci.yml) and [the release runner's append grant](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/workloads.yaml) | Real, in this repository |
| [ASP, Section 6](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#6-runtime-protection-and-vulnerability-disclosure) | Real, in this repository |
| The filed artifacts and their metadata in the live evidence repository | Notional, would exist in a live system |

## How It Was Verified

- The register check confirms each type's job and file appear in its template or the release gate's report list, and each activity's outcome claims a control. It also confirms only the two filing runners hold the append role.
- The test proves that the check rejects seven broken copies of the register. It also proves a release files one tagged artifact per type, the two SAST reports file apart, and a pipeline missing a job is refused.
