# AP-2.21.1: Ephemeral, Containerized Build Runner Provisioning

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-08-05, on the demo clock |
| Story | [AP-2.21](https://github.com/jessestarkey/Kestrel/issues/579) |
| Issue | [#580](https://github.com/jessestarkey/Kestrel/issues/580) |
| Performed by | Platform Team |
| Approved by | Platform Team lead and the Security Team, through the merge request |
| Controls supported | CM-2(6) (partial), SA-3(1) (partial) |

## What Was Done

Every pipeline job runs in a fresh pod that GitLab Runner’s Kubernetes executor creates on Platform Prod’s AKS cluster and deletes when the job ends. Each runner’s known image comes from Artifactory, and jobs may use only Artifactory images and services.

There are six runners: one each for the Platform Team, the Data Team, the ML Team, and the two mission teams, and one protected release runner scoped to the release project. Their Helm values and namespace manifests are rendered from one file.

## Artifacts

| Artifact | Kind |
|---|---|
| [The runner definitions](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/runners.yaml), [the generator](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/render.py), and [the rendered values and manifests](https://github.com/jessestarkey/Kestrel/tree/main/infra/pipeline) | Real, in this repository |
| [The runner check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check.py) and [its test of broken settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check.py) | Real, in this repository |
| The runners’ Helm releases on the cluster, and each runner’s registration in GitLab with its scope, tags, and protection | Notional, would exist in a live system |

## How It Was Verified

- The check confirms every runner uses the Kubernetes executor and allows only Artifactory images, and that exactly one runner is protected for release. The rendered config of each runner parses as TOML, and its manifests pass kubeconform in strict mode. They run in the Validate infrastructure workflow.
