# DE-2.3.4: Container and Orchestration Logging Automation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DE-2.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-12 (partial), for the configuration the other container activities define |

## What Was Done

Every cluster gets its audit configuration from the AKS module at provisioning, so no cluster can be built without its logging. The module sets the API server audit log, the Defender sensor, and the Container Insights rule. Variable validation refuses a cluster that drops a required stream.

A new container logging check runs on every pull request. It fails a cluster built outside the module, a module without the audit log, sensor, or collection rule, and a spoke without the Containers plan. It also fails a Container Insights table that no longer reaches the k8s index, and a registry webhook that drops an event or a repository.

Confluence's file-based audit and access logs are not container output, so this activity does not collect them. They still need a log shipper beside the application, which PLAT-1218 tracks.

## Artifacts

| Artifact | Kind |
|---|---|
| [The AKS module](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/modules/aks/main.tf) and [its variables](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/modules/aks/variables.tf) | Real, in this repository |
| [The container logging check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/check_container_logging.py) and its test | Real, in this repository |
| Pull request runs of the check | Notional, would exist in a live system |

## How It Was Verified

- The container logging check passes, and its test rejects 10 broken copies, among them a cluster outside the module, no sensor, no Kubernetes events, the plan off, and events posted in the clear.
- The AKS module, spoke, and Artifactory OpenTofu tests pass, and every spoke plans with its values.
