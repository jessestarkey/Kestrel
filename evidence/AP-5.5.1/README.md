# AP-5.5.1: Deployed Version/Environment Inventory Collection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-5.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-8(2) (partial) |

## What Was Done

Each day the deployment inventory reads what each production cluster runs and writes it to each application's Assets record. It writes the observed version, image, spoke, and time, beside the certified values and never over them. Namespace labels that differ from the record keys are mapped, and products deployed only to Platform Prod are named.

A check holds the inventory's targets to the production spokes and its routes to known teams. The on-premises targets behind F35 and the aircraft join later.

Items to confirm on a live system:
- The release runner identity holds AKS RBAC Reader on each production cluster, Key Vault Reader on each spoke vault, and Log Analytics Reader on the workspace, and the KUBE_API and KUBE_CA variables reach each private API server, owned by the Platform Team, by 2028-12-15.
- The observed attributes exist on the Assets application object type, owned by the Security Team, by 2028-12-15.

## Artifacts

| Artifact | Kind |
|---|---|
| [The inventory rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/deployments.yaml), [the inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/deployments.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/test_deployments.py) | Real, in this repository |
| [The Assets schema](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/assets-schema.yaml) | Real, in this repository |
| [The runtime audit pipeline](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/runtime-audit.gitlab-ci.yml) and [its export](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/runtime_export.py) | Real, in this repository |
| The observed attributes in Assets | Notional, would exist in a live system |

## How It Was Verified

- The inventory test confirms each running workload is read with its version and spoke, sidecars are ignored, and only observed attributes are written.
