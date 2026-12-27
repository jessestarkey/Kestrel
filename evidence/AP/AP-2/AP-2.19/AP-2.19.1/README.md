# AP-2.19.1: Admission/Policy-as-Code Engine Deployment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-12, on the demo clock |
| Story | [AP-2.19](https://github.com/jessestarkey/Kestrel/issues/572) |
| Issue | [#573](https://github.com/jessestarkey/Kestrel/issues/573) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | None, since the outcome's mappings are carried by AP-2.19.2 and AP-2.19.3 |

## What Was Done

Open Policy Agent is the one policy engine across the pipeline and the clusters. Gatekeeper runs it at every cluster's admission, installed under CCB-2027-036, and the pipeline runs it through Conftest for OpenTofu plans and through Gator for Kubernetes manifests. Gator uses the same templates and constraints the clusters enforce, so a manifest admission would refuse fails in the pipeline first.

The engine fails closed at admission. When Gatekeeper or Ratify cannot answer, admission refuses the pod rather than admitting it unchecked, as decision CCB-2027-038 records. Admission stays in place even though the pipeline checks first, since a workload can reach a cluster by another path.

## Artifacts

| Artifact | Kind |
|---|---|
| [The policy gate template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/policy-gate.gitlab-ci.yml) and [the job image](https://github.com/jessestarkey/Kestrel/blob/main/infra/images/containers/build-base/Containerfile), with Conftest and Gator | Real, in this repository |
| [Gatekeeper's settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/admission/gatekeeper-values.yaml), failing closed | Real, in this repository |
| [Decision CCB-2027-038](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| A refused deployment in a pipeline log and in Gatekeeper's audit | Notional, would exist in a live system |

## How It Was Verified

- The [admission check](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/admission/check.py) confirms every rule denies, checks pods, and exempts only the system namespaces. It also confirms each rule's exemptions match the register, and the workflow tests the rules at the release the clusters run. Its test rejects 14 broken settings, such as an admission rule that only warns.
