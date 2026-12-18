# DI-4.3.1: Unapproved Service Detection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-4.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-7(1) (partial) |

## What Was Done

The service restriction policy from batch 7 now has a live comparison. An hourly configuration drift job on the key import host reads ACAS's port enumeration for every host, from its service detection and port scanner plugins. It holds each host to the services of the asset type its Assets record names. A host with no asset type is held to every asset type its segment allows, from the network places the Splunk render already derives.

Any open port outside that set becomes a finding with the asset's owner, spoke, and environment from the inventory. A finding on a DMZ-facing or Tier 0 segment is high, under CMP Section 6. Defender for Cloud CSPM's own recommendations cover cloud machines the same way, and the job reads them through Resource Graph. The service monitor is one of four in the configuration monitoring register, which `infra/drift/check.py` holds to the service restriction policy and the segment plan.

Items to confirm on a live system:
- The key import host's Azure sign-in holds Reader at the KESTREL management group and can run the three Resource Graph queries, owned by the Platform Team, by 2028-12-15.
- ACAS's analysis export returns plugins 11219, 14272, and 34220 for each repository in the form the job reads, owned by the Platform Team, by 2028-12-15.

## Artifacts

| Artifact | Kind |
|---|---|
| [The configuration monitoring register](https://github.com/jessestarkey/Kestrel/blob/main/infra/drift/monitoring.yaml) | Real, in this repository |
| [The drift job](https://github.com/jessestarkey/Kestrel/blob/main/infra/drift/drift.py), [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/drift/test_drift.py), and [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/verify-configuration-drift.yml) | Real, in this repository |
| [The register check](https://github.com/jessestarkey/Kestrel/blob/main/infra/drift/check.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/drift/test_check.py) | Real, in this repository |
| [The service restriction policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/service-restriction.yaml) | Real, in this repository |
| [CMP, Section 6](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan) | Real, in this repository |
| Each hour's port enumeration and the findings from it | Notional, would exist in a live system |

## How It Was Verified

- The drift job's test runs it twice over notional exports and confirms each finding, rating, queue, and deadline, then that a fixed finding resolves once and a standing one keeps its first-seen time.
- In the test, Telnet on a Tier 0 domain controller is high, a service the host's segment allows raises nothing, and an unlisted port on a dev/test spoke is low.
- The register check passes, and its test rejects 21 broken registers, such as a class no monitor watches, storage watching encryption, and a deadline apart from CMP Section 6.
