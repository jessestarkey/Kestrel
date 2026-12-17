# NE-2.12.3: Boundary Enforcement Validation Against PPSM

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-2.12](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4(22) (partial) |

## What Was Done

The existing PPSM check compares the rule base as written. Two comparisons now cover what is deployed and what is actually reachable.

First, the nightly network drift job reads the rule base as Panorama returns it. A validator takes the plan's prior state, which holds the deployed rules and service objects, and works out each boundary every allow rule crosses and the ports it opens. Any crossing no entry registers under that rule's name fails the job, and Splunk's existing drift finding raises it. An entry whose rule is not deployed is reported without failing the job, since a registration can precede its rule. The rule base and the validator read crossings through one shared module, so the two comparisons cannot drift apart.

Second, a Splunk detection raises any session the hubs allowed to or from outside on a direction, transport, and port the baseline does not register. Its lookup is generated from the baseline by the Splunk render, so it changes with the baseline. This catches an unregistered service even on a correctly configured device. The attack surface intake under NE-3.7 adds the view from outside, raising any open service on KESTREL's public address that the baseline does not register inbound.

Items to confirm on a live system:
- The Panorama provider's prior state names each rule's zones, applications, and services as the validator reads them, owned by the Platform Team, by 2028-10-31.
- The firewall traffic logs in Splunk carry `src_zone`, `dest_zone`, `transport`, `dest_port`, and `action="allowed"` as the detection reads them, owned by the Security Team, by 2028-10-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The validator](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ppsm_validate.py), [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_ppsm_validate.py), and [the shared crossing module](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ppsm_lib.py) | Real, in this repository |
| [The drift job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/network-drift.gitlab-ci.yml) and [the drift detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/network-drift.yaml) | Real, in this repository |
| [The reachability detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/ppsm-reachability.yaml) and its lookup in the rendered detections app | Real, in this repository |
| [The matrix page](https://github.com/jessestarkey/Kestrel/wiki/Ports-Protocols-and-Services-Matrix) and [CMP appendix](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#appendix-reference-data-and-configuration-baselines) | Real, in this repository |
| The nightly validation reports and any findings | Notional, would exist in a live system |

## How It Was Verified

- The validator's test builds Panorama's state from the committed rule base and confirms it passes clean. It then catches an outbound rule added on a device, SSH opened inbound to the DMZ, and a rule on an unregistered service port, and reports a removed rule without failing.
- The Splunk render and its check pass with the lookup generated from the baseline, and the PPSM check and its test pass.
