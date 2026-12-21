# NE-1.7.4: Rogue Device Detection and Quarantine

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-1.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-7(20) (partial) |

## What Was Done

ISE now quarantines any device that fails authentication, fails posture, or presents an unregistered address. The quarantined port stays up but takes a downloadable ACL. On premises it reaches only the ISE policy service node and the patch and endpoint protection services. On the ground segment it reaches only the site's node, since no remediation runs over the network there.

Two Splunk detections raise each quarantine. On premises, the finding goes to the Security Team's on-call analyst. On the ground segment, it goes to the fleet operations watch, and the detection names whether the address is unregistered or seen on another port. The ground segment detection takes no automated action, like every fleet detection.

Quarantine ends when the device reauthenticates and passes, or when an analyst releases it once the cause is fixed. Each quarantine is reconciled against the inventory under Unmanaged/Rogue Device Discovery.

Items to confirm on a live system:
- The quarantine profile and its downloadable ACL on each policy service node, and a quarantine and release on the bench.

## Artifacts

| Artifact | Kind |
|---|---|
| [The admission register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/nac.yaml), quarantine block, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_nac.py) | Real, in this repository |
| [The admission detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/network-admission.yaml) and [the ground segment one](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/ot-admission.yaml) | Real, in this repository |
| [The automation register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/automation.yaml), with the ground segment detection held for people | Real, in this repository |
| The quarantine ACL on each node | Notional, would exist in a live system |

## How It Was Verified

- The admission check confirms quarantine names its profile and ACL, the ground segment quarantine admits only the policy service node, and each detection searches for the profile.
- The Splunk render check confirms the rendered searches match the detections, and the automation check confirms the ground segment detection sends nothing to SOAR.
- Its test rejects a ground segment quarantine with a path out, a missing profile, and a missing detection.
