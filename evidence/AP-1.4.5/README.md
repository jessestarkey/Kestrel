# AP-1.4.5: COTS/Third-Party Integration Boundary Threat Modeling

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-23, on the demo clock |
| Story | [AP-1.4](https://github.com/jessestarkey/Kestrel/issues/494) |
| Issue | [#499](https://github.com/jessestarkey/Kestrel/issues/499) |
| Performed by | PMO ISSE, with the Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | SA-11(2) (partial) |

## What Was Done

Confluence Data Center is modeled at the boundary KESTREL builds around it, not its internals. The model covers sign-in through Entra ID, scripts calling the REST API with personal access tokens, and the path from the DMZ edge through the hub load balancer, both hub firewalls, and the Istio gateway. It also covers the managed PostgreSQL server, the NFS shared home, and the Platform Prod Key Vault, each reached through its own private endpoint, and the logs sent to the security workspace. The application link with the service desk and the pipeline job that publishes plans appear as links, with the service desk and the runners out of scope.

Each asset in the model is copied from the program's libraries, so it describes what the code builds. Confluence was added to Platform Prod for this model, beside the service desk and under the same Atlassian license, with flow F44 and its own deny-all namespace. GitLab, Artifactory, and Dependency-Track follow as boundary models, due 2028-03-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [Confluence's model](https://github.com/jessestarkey/Kestrel/blob/main/threat-models/models/modular-apps-repo/confluence) and [its intake record](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/records/confluence.yaml) | Real, in this repository |
| [Confluence's namespace](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/namespaces/plat-prod/confluence.yaml), [its database](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/databases/kestrel.auto.tfvars), and [flow F44](https://github.com/jessestarkey/Kestrel/blob/main/docs/01-system-description.md) | Real, in this repository |
| The NFS shared home mounted with encryption in transit | Notional, designed and not yet built |
| [ASP, Section 2](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#2-security-requirements-and-threat-modeling), version 1.5 | Real, in this repository |
| [Decision CCB-2027-064](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |

## How It Was Verified

- The model validator confirms every asset sits in one boundary and no other, every link resolves, and every design row matches the library. The library check confirms each asset traces to the code.
- The flow, service integration, key register, and logging checks confirm Confluence's namespace, database, key, and log export. The databases root's OpenTofu tests pass with the new server.
