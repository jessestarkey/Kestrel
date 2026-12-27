# AI-4.3.2: Egress Allow-Listing and Data-Exfiltration Monitoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-08-24, on the demo clock |
| Story | [AI-4.3](https://github.com/jessestarkey/Kestrel/issues/758) |
| Issue | [#760](https://github.com/jessestarkey/Kestrel/issues/760) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-132](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-7(5) (partial), SC-7(10) (partial) |

## What Was Done

The training subnet reaches only two destinations through the rule base: the shared services' registry, mirror, and resolvers, and the security monitoring platform. The check derives that list from the rule base and fails if it differs from the register.

Each destination carries a direction and an hourly ceiling on what the subnet may send it. The registry and mirror are pull-only, so a push to them the size of a corpus or a set of weights stands out.

[The egress detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/training-egress.yaml) alert the Security Team on a transfer above a destination's ceiling and on any connection the firewall refuses. The check holds each search's ceilings to the register.

Azure Machine Learning's nodes also need three Azure service tags outbound when they have no public IP. The rule base carries none of them, so those rules wait for the Configuration Control Board with the GPU quota answer, and are listed in the register as pending.

Items to confirm on a live system:
- The hub firewall's traffic logs carry the byte counts and actions the detections read, owned by the Security Team, on the first training run.
- The three service tag rules are approved and added before the first cluster starts, owned by the Platform Team, with provider item gpu-quota.

## Artifacts

| Artifact | Kind |
|---|---|
| The network section of [the training register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/training.yaml) | Real, in this repository |
| [The egress detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/training-egress.yaml), rendered into the [detections app](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/apps/kestrel_detections/default/savedsearches.conf) | Real, in this repository |
| Alerts from real traffic | Notional, would exist in a live system |

## How It Was Verified

- The training check's test rejects an egress rule the register omits, a destination with no volume, and a ceiling the detection does not hold.
- The Splunk render's check confirms the app matches the detection files.
