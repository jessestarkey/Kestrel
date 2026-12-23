# AI-7.1.2: Automated Patching and Remediation Workflow

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [AI-7.1](https://github.com/jessestarkey/Kestrel/issues/863) |
| Issue | [#865](https://github.com/jessestarkey/Kestrel/issues/865) |
| Performed by | ML Team, on Platform Team tooling |
| Approved by | Configuration Control Board, [CCB-2027-164](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-2(5) (partial) |

## What Was Done

The daily `retraining-patch` job reads the open retraining tickets from the nightly findings run and decides one action for each. A finding on an image the program builds starts that image's rebuild pipeline in its own project. The rebuild comes from the patched base and opens a merge request that merges once its pipeline passes and an engineer approves it.

A fix that moves a training framework, such as torch or Flower, goes through the dependency update policy instead, since it changes what a model learns. A managed component waits on its provider's fix. Any finding open at half its VPMP deadline fails the job, which Splunk raises to the ML Team lead and the ISSM.

The findings run now keeps the ticket rows it reads as an artifact, so the patch job needs no service desk token of its own.

Items to confirm on a live system:
- That each rebuild project's image pipeline accepts the REBUILD trigger and opens its merge request, once those projects exist.

## Artifacts

| Artifact | Kind |
|---|---|
| [The retraining register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/retraining.yaml), patching | Real, in this repository |
| [The patch script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/retraining_patch.py) and [the retraining template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/retraining.gitlab-ci.yml) | Real, in this repository |
| [The findings template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/findings.gitlab-ci.yml), ticket rows kept | Real, in this repository |
| [The detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/retraining-pipeline.yaml), a finding past half its deadline | Real, in this repository |

## How It Was Verified

- The check confirms only program-built images are rebuilt, each names its project, and torch and torchvision go to the dependency policy.
- The script test routes each kind of finding to its action and escalates one at half its deadline, not before.
