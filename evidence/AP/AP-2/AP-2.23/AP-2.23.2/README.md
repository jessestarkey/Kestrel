# AP-2.23.2: Unauthorized Pipeline Modification Detection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-20, on the demo clock |
| Story | [AP-2.23](https://github.com/jessestarkey/Kestrel/issues/585) |
| Issue | [#587](https://github.com/jessestarkey/Kestrel/issues/587) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | SA-10 (partial) |

## What Was Done

A [pipeline integrity guard](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/pipeline_guard.py) now runs first in every KESTREL pipeline. A GitLab pipeline execution policy injects it into the reserved .pipeline-policy-pre stage for the whole group, and refuses both [skip ci] and project variable overrides. The guard has three conditions. First, the project must run its pipeline from the default definition file. Second, the definition may include only GitLab's own templates, files under the code-owned pipeline paths, and the platform templates at a release tag, which is now a protected tag. Third, on a protected branch the commit must come from a merged merge request, and if that request changed a pipeline path, every code owner rule on it must be approved.

A refusal stops every later stage. The group's job event webhook carries the result to Splunk, which keeps only the guard's events and drops the rest before indexing, since planned volume already sits at the license's 80 percent line. A refusal on main or a release tag raises a high-severity alert. The guard reads YAML with PyYAML, which build-base 2027.11.5 installs through Artifactory, pinned by the hash PyPI publishes. Decision CCB-2027-045 records the design and its conditions.

## Artifacts

| Artifact | Kind |
|---|---|
| [The guard](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/pipeline_guard.py), [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_pipeline_guard.py), and [the template that runs it](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/pipeline-integrity.gitlab-ci.yml) | Real, in this repository |
| [The pipeline execution policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/security-policies/policy.yml), [the protected release tags](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/protected-branches.yaml), and [the job event webhook](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/webhooks.yaml) | Real, in this repository |
| [The Splunk detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/source-control.yaml) and [the job event filter](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/apps/kestrel_parsing/default/transforms.conf) | Real, in this repository |
| [The build-base Containerfile](https://github.com/jessestarkey/Kestrel/blob/main/infra/images/containers/build-base/Containerfile), version 2027.11.5 | Real, in this repository |
| [Decision CCB-2027-045](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| A refused pipeline and its Splunk alert | Notional, would exist in a live system |

## How It Was Verified

- The guard test runs against a fake GitLab API. It accepts three legitimate pipelines and refuses twelve ways around the review. These include a template at a branch, a remote include, a nested include, a commit with no merged merge request, and one code owner rule left unapproved.
- The GitLab check confirms the policy, the template, the protected tags, the webhook, and the Splunk filter and detection agree with each other and with the guard. It also confirms the guard treats as pipeline paths only paths CODEOWNERS holds. Its test rejects seventeen broken settings, eight of them for the guard.
- The Splunk check confirms planned volume stays within the license headroom, and that the job event sourcetype has its parsing. The PyYAML hash was taken from the wheel downloaded from PyPI.
- The policy fields, the reserved stage, and its stop on failure, the approval state, commit, and diff APIs, and the job event payload were read from GitLab's documentation. These still need confirming on the live instance: the running GitLab version, that a merge or squash commit returns its merge request, and that the templates project admits the group's job tokens.
