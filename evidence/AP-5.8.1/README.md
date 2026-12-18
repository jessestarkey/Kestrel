# AP-5.8.1: Runtime Secrets Inventory and Usage Audit

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-5.8](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-5(7) (partial) |

## What Was Done

Each day the runtime audit lists the secrets present in each production cluster without reading any Secret. It finds values written into pod definitions, Kubernetes Secrets the pods mount, and secrets in each running image's layers, which Trivy scans. It reconciles them with the spoke's Key Vault, the secrets register, and each vault secret's last read from the vault's audit log.

A mounted Secret passes only when a SecretProviderClass syncs it from the vault or a cert-manager Certificate in the repository issues it. A secret the register does not record, a mount of an object the vault lacks, or a vault secret unread since a rotation more than 30 days old is a finding. A finding fails the job, and Splunk raises it.

Items to confirm on a live system:
- The release runner identity holds AKS RBAC Reader on each production cluster, Key Vault Reader on each spoke vault, and Log Analytics Reader on the workspace, and the KUBE_API and KUBE_CA variables reach each private API server, owned by the Platform Team, by 2028-12-15.
- Trivy's secret scanner pulls each running image from Artifactory with the release runner's identity, owned by the Platform Team, by 2028-12-15.

## Artifacts

| Artifact | Kind |
|---|---|
| [The audit](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/runtime_secrets.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_runtime_secrets.py) | Real, in this repository |
| [The runtime audit pipeline](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/runtime-audit.gitlab-ci.yml) and [its export](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/runtime_export.py) | Real, in this repository |
| [The Splunk detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/runtime-audit.yaml) | Real, in this repository |
| The daily audit findings | Notional, would exist in a live system |

## How It Was Verified

- The audit test confirms the repository's own SecretProviderClasses and register pass clean, and that each of the six finding classes is raised.
