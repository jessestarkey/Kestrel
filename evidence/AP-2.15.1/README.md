# AP-2.15.1: IaC Scanning Tool Integration Into CI Pipeline

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-01, on the demo clock |
| Story | [AP-2.15](https://github.com/jessestarkey/Kestrel/issues/560) |
| Issue | [#561](https://github.com/jessestarkey/Kestrel/issues/561) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-090](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-6(1) (partial) |

## What Was Done

GitLab IaC Scanning now runs on every commit and merge request, through a platform template that pulls the KICS analyzer through Artifactory. It reads OpenTofu files, Kubernetes manifests, Containerfiles, and Ansible playbooks. The merge request approval policy that holds new SAST findings already covers this scanner, so a new Critical or High finding holds the merge until the PMO ISSE approves it.

The design asks for the rendered plan to be scanned as well as the template. Conftest already checks each rendered OpenTofu plan before it applies, in the landing zone pipeline and the policy gate, and the check confirms both still run.

The analyzer ran against this repository in Docker. With GitLab's default exclusions for test fixtures, it found 10 Critical findings, which the misconfiguration baseline resolves.

Items to confirm on a live system:
- That the approval policy holds a merge on a planted Critical finding from KICS.

## Artifacts

| Artifact | Kind |
|---|---|
| [The IaC scanning template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/iac-scanning.gitlab-ci.yml) | Real, in this repository |
| [The check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/iac/check.py), with its test of broken settings | Real, in this repository |
| [The ASP, version 1.11](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 3 | Real, in this repository |
| The first scan in each project's pipeline | Notional |
