# DE-2.3.3: Container Image Tracking

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DE-2.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-12 (partial) |

## What Was Done

Artifactory now sends registry events to Splunk through two webhooks that cover every local repository. The Docker webhook sends each image push, promotion, and deletion. The artifact webhook sends each file deployment, move, copy, and deletion, which covers model versions and SBOMs.

Both post to the HTTP Event Collector on the heavy forwarders over TLS, with the collector token, which the pipeline supplies from Key Vault, in a custom header. A new registry events source in the source register lands them in the k8s index under their own sourcetype.

Records are keyed to the image digest, never the tag. Two new detections join the registry's records to the digests Container Insights reports running. The first flags a running platform image whose digest Artifactory never recorded a push for. The second flags an image deleted while a cluster still runs it.

Pulls into clusters come from Kubernetes events and the container inventory. Pulls by builds and workstations appear only in Artifactory's request log, which is not collected yet.

Items to confirm on a live system:
- That the Docker webhook's sha256 field is the manifest digest the cluster reports, owned by the Security Team, at the first push after the webhooks apply.
- That the collector's raw endpoint accepts the webhook's custom Authorization header, owned by the Platform Team, at the first push after the webhooks apply.

## Artifacts

| Artifact | Kind |
|---|---|
| [The registry webhooks](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/webhooks.tf) and [their test](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/tests/artifactory.tftest.hcl) | Real, in this repository |
| [The registry events source](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml) and [its timestamp entry](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/timestamps.yaml) | Real, in this repository |
| [The image tracking detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/container-images.yaml), rendered into the detections app | Real, in this repository |
| Registry events and image findings in Splunk | Notional, would exist in a live system |

## How It Was Verified

- The Artifactory tests confirm both webhooks cover every local repository, send the named events, and post to the collector over TLS.
- The Splunk source and timestamp checks pass with the new source, and render.py --check confirms the rendered detections match their YAML.
