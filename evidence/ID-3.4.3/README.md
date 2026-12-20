# ID-3.4.3: Mutual TLS

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-3.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-9 (partial) |

## What Was Done

Every connection between two KESTREL workloads is mutual TLS. Every workload namespace requires STRICT mutual TLS, and the check fails any namespace or destination rule that relaxes it. Splunk's forwarders and indexers require each other's certificates.

Two connections fall short and are recorded with what stands in. The edge gateway re-encrypts to the internal ingress gateways without a client certificate, and network devices send syslog without one. Each has a compensating network restriction and a review trigger.

Items to confirm on a live system:
- That a plaintext call into a workload namespace is refused at the sidecar.

## Artifacts

| Artifact | Kind |
|---|---|
| [The service authentication rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/workloads.yaml), in the non-person entity inventory's service_authentication section, and [their check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_service_authentication.py), with its test | Real, in this repository |
| [The AMP](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan), Section 2 | Real, in this repository |
