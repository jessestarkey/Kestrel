# NE-2.1.3: Private Network Endpoint Monitoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-2.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-7(4) (partial) |

## What Was Done

The endpoint register lists every managed service reached through a private endpoint, and Splunk watches each one in three ways.

A daily job on the key import host resolves each service's name through KESTREL's resolvers. A public address, an address outside the spoke's endpoint subnet, or no answer raises a high finding. The Key Vaults are resolved by the existing vault network job.

Splunk also raises each attempt Azure Policy denies to turn public access back on, and each deleted endpoint or endpoint connection. Flows to an endpoint subnet that the hub denies raise a medium finding, and a stale job raises its own.

Items to confirm on a live system:
- The key import host's resolvers answer each endpoint name, owned by the Platform Team, by 2028-09-30.
- The traffic analytics records carry FlowStatus and DeniedInFlows as the detection reads them, owned by the Security Team, by 2028-09-30.
- Azure OpenAI's name resolves through the cognitive services zone, or the private DNS root adds the OpenAI zone. Owned by the Platform Team, by 2028-09-30.

## Artifacts

| Artifact | Kind |
|---|---|
| [The endpoint register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/private-endpoints.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_private_endpoints.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_private_endpoints.py) | Real, in this repository |
| [The posture script](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/endpoint_posture.py), [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_endpoint_posture.py), and [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/verify-private-endpoints.yml) | Real, in this repository |
| [The endpoint detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/endpoint-posture.yaml) and [the source](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml) | Real, in this repository |
| [CMP, Section 10, Boundary and API Protection](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#10-boundary-and-api-protection) | Real, in this repository |
| The daily posture results and any findings they raise | Notional, would exist in a live system |

## How It Was Verified

- The endpoint check passes, and its test rejects eleven broken registers, including a missing service, a wrong zone, and a missing policy.
- The posture test decides five resolutions correctly, and reads the recovery keys subscription's subnet from its own root. The Splunk check passes.
