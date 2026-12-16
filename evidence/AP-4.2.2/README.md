# AP-4.2.2: Artifact Bundle Tamper Detection and Blocking

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-01, on the demo clock |
| Story | [AP-4.2](https://github.com/jessestarkey/Kestrel/issues/624) |
| Issue | [#626](https://github.com/jessestarkey/Kestrel/issues/626) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-091](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-7(6) (partial) |

## What Was Done

A failed integrity check stops the deployment unconditionally. The verify job and the deployment job cannot be allowed to fail, and the release gate's override does not apply to them. The manifest tool prints a bundle-integrity-failure event naming each changed, missing, or added member, and exits with its own code.

Splunk keeps the verify jobs' events from the group's job webhook, alongside the guard's. A critical detection fires on any failed verify job, and the Security Team works it as an incident under the IRP rather than through the release gate.

Items to confirm on a live system:
- That a failed verify job's event reaches Splunk through the heavy forwarders' filter.
- A tabletop of an integrity failure with the Security Team.

## Artifacts

| Artifact | Kind |
|---|---|
| [The bundle integrity template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/bundle-integrity.gitlab-ci.yml) | Real, in this repository |
| [The Splunk detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/pipeline-governance.yaml) and [the forwarders' filter](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/render.py) | Real, in this repository |
| The first tabletop record | Notional |

## How It Was Verified

- `python infra/pipeline/check_bundle.py` fails a verify job allowed to fail or a deployment without the inline check.
- `python infra/splunk/check.py` and `python infra/splunk/test_check.py` pass with the new detections, and `python infra/splunk/render.py` regenerated the apps.
