# AP-2.16.1: CIS/Benchmark Hardening Check Integration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-27, on the demo clock |
| Story | [AP-2.16](https://github.com/jessestarkey/Kestrel/issues/563) |
| Issue | [#564](https://github.com/jessestarkey/Kestrel/issues/564) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-096](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-6(1) (partial) |

## What Was Done

Trivy now checks every image and its runtime configuration against the container hardening benchmark before signing. The benchmark is the restricted Pod Security Standard plus the runtime baseline's privilege, filesystem, and resource settings, written as 16 required Trivy checks. Each check names the runtime baseline setting or Pod Security Standard control it enforces, so the benchmark cannot drift from the baseline.

The template's scan job runs Trivy 0.77.0 through Artifactory's Docker Hub remote, with only the checks embedded in that release. It needs no vulnerability database and no route outside KESTREL, since GitLab Container Scanning already covers vulnerabilities. It reads the pushed image's configuration, where the image's user is set, and the release's rendered manifests, where privilege, host access, capabilities, seccomp, and limits are set. The gate job then fails on any required check that no unexpired waiver covers, and the signing job waits for it.

Run against this repository, the benchmark passes KESTREL's three Containerfiles and its platform manifests with one waiver, for kube-bench (AP-2.16.2). Its first run found the kube-bench job had no seccomp profile, which was fixed rather than waived, and the job now sets RuntimeDefault and resource requests. That also closes two open findings in the IaC baseline.

Adding Trivy exposed the batch 1 gap in the kube-bench image path, which named no Artifactory repository. It now comes through the Docker Hub remote, which serves the aquasec namespace for both tools. The Artifactory check now reads every image a Kubernetes manifest or pipeline template names, so a path like that fails.

Items to confirm on a live system:
- The scan job reading a pushed image from Artifactory with the runner's registry access, and the gate holding the signing job on a planted root image.

## Artifacts

| Artifact | Kind |
|---|---|
| [The container hardening benchmark](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/hardening/benchmark.yaml) | Real, in this repository |
| [The scan and gate template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/container-hardening.gitlab-ci.yml) | Real, in this repository |
| [The gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/hardening_gate.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_hardening_gate.py) | Real, in this repository |
| [The check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/hardening/check.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/hardening/test_check.py) of broken settings | Real, in this repository |
| [The kube-bench job](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/baseline/kube-bench.yaml), with its image path and seccomp profile fixed | Real, in this repository |
| The first scan in a team's pipeline | Notional |

## How It Was Verified

- Trivy 0.77.0 ran in Docker over `infra/kubernetes` and `infra/images` with `--skip-check-update`, and the gate passed the reports with three kube-bench checks waived under HW-001. Image configuration scanning ran with networking off, confirming it needs no download.
- Sample manifests confirmed the ID of each required check, from KSV-0001 to KSV-0104.
- `python infra/pipeline/scripts/test_hardening_gate.py` passes nine cases, failing a root image, a writable root filesystem, a missing memory limit, an expired or borrowed waiver, and a waived manifest that turns privileged.
- `python infra/policy/hardening/check.py` passes, and its test rejects 19 broken copies.
- `python infra/artifactory/check.py` passes, and fails on the old kube-bench path and on the Trivy image without the aquasec namespace.
