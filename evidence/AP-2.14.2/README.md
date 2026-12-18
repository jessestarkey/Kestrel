# AP-2.14.2: Lineage Reporting and Staleness Alerting

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-2.14](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SR-4 (partial), SR-4(2) (partial) |

## What Was Done

Each day the runtime audit runs a lineage report on every production cluster. For each image KESTREL built that the cluster runs, it verifies the image's lineage attestation with Cosign and reads back the base and its digest. It then asks Artifactory for each approved base's current digest and the date each digest was published.

The report alerts when a base has a newer digest, is more than 45 days old, or is past its upstream's end of life. The threshold allows one missed monthly rebuild of the golden images, and the base image list now records it with each upstream's end of life. A build on a base past end of life now fails as well. Each alert names the owning team from the namespace label, and a failed run raises a low finding in that team's queue.

Items to confirm on a live system:
- The release runner identity holds AKS RBAC Reader on each production cluster, Key Vault Reader on each spoke vault, and Log Analytics Reader on the workspace, and the KUBE_API and KUBE_CA variables reach each private API server, owned by the Platform Team, by 2028-12-15.
- Cosign reads each running image's lineage attestation from Artifactory with the release runner's identity, owned by the Platform Team, by 2028-12-15.

## Artifacts

| Artifact | Kind |
|---|---|
| [The lineage report](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/lineage_report.py), [its inputs](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/lineage_inputs.py), and [their test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_lineage_report.py) | Real, in this repository |
| [The base image list](https://github.com/jessestarkey/Kestrel/blob/main/infra/images/containers/base-images.yaml) and [the end-of-life gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/base_lineage.py) | Real, in this repository |
| [The runtime audit pipeline](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/runtime-audit.gitlab-ci.yml) and [its export](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/runtime_export.py) | Real, in this repository |
| [The Splunk detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/runtime-audit.yaml) | Real, in this repository |
| The daily lineage reports and alerts | Notional, would exist in a live system |

## How It Was Verified

- The lineage report test confirms a current base raises nothing, and that a superseded, aged, undated, or end-of-life base each raises its own alert naming the owning team.
- The base lineage test confirms a KESTREL image inherits its upstream's end of life and fails once past it.
