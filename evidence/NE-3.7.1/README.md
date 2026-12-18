# NE-3.7.1: Internet-Facing Asset and Exposure Discovery

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-3.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-5(4) |

## What Was Done

Tenable Attack Surface Management discovers what anyone outside can see of KESTREL: names, addresses, certificates, and open services. Its discovery runs continuously from two seeds, KESTREL's public zone and the access point's one address. KESTREL runs no internet scanner of its own. The attack surface register records the seeds, and its check refuses any seed that is not the public zone or an access point address inside an RFC 5737 documentation range, so nothing real is ever handed to the service.

An intake job runs each hour on Platform Prod's cluster, beside the VPMP tiering job, and reconciles what the service found with KESTREL's own records. It reports three kinds of difference. A name outside the public zone or an address that is not the access point's is an unrecorded asset. An open port the PPS baseline does not register inbound is an unregistered service. A public name presenting a certificate outside DoD PKI, or an expired one, is a certificate finding. Each opens a ticket under Exposure Finding Remediation Tracking.

The job reaches the service under F30, through a new rule base rule and URL category that the check ties to the job's Cilium policy, and the system description's F30 now names it. Its token is a registered vault secret granted only to the job's identity. The Security Team also reviews each month's findings against the zone, the baseline, and the inventory, and files a record from the template.

Items to confirm on a live system:
- The service's API host and inventory fields, which the job reads as placeholders until confirmed, owned by the Security Team, by 2028-11-30.
- The two seeds are entered as the service's sources, and nothing else, owned by the Security Team, by 2028-10-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The attack surface register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/attack-surface.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_attack_surface.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_attack_surface.py) | Real, in this repository |
| [The intake job](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/exposure.py), [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_exposure.py), [its deployment](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/dependency-track/exposure-intake.yaml), and [its image](https://github.com/jessestarkey/Kestrel/blob/main/infra/images/containers/exposure-intake/Containerfile) | Real, in this repository |
| [The review record template](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/attack-surface-reviews/TEMPLATE.yaml) | Real, in this repository |
| The service's discovered inventory, the monthly review records, and the tickets | Notional, would exist in a live system |

## How It Was Verified

- The intake job's test classifies invented assets correctly: a recorded name over 443 raises nothing, while an unknown name, a stray address, SSH on the access point, a non-DoD certificate, and an expired one each raise their class.
- The attack surface check passes, and its test rejects fifteen broken registers, including a real address as a seed and another domain as a seed.
- The rule base, PPSM, workload identity, secrets, image, and Dependency-Track checks pass with the job's rule, entry, identity, tokens, and image.
- Tenable's API reference confirms sources by domain and address range, saved-filter alerts, and asset exports. It does not state the API host, which stays a confirm item.
