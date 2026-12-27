# NE-1.4.4: Out-of-Band Management Network Isolation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-07-15, on the demo clock |
| Story | [NE-1.4](https://github.com/jessestarkey/Kestrel/issues/336) |
| Issue | [#340](https://github.com/jessestarkey/Kestrel/issues/340) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | SC-7(13) (partial) |

## What Was Done

Each site’s management interfaces sit on an out-of-band network, cabled apart from the production data planes and reachable only from the privileged access platform’s session hosts. The hub firewalls’ management interfaces sit on their own subnet and never forward traffic.

## Artifacts

| Artifact | Kind |
|---|---|
| [The segment plan](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/segments.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_segments.py), and [the test of broken plans](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_segments.py) | Real, in this repository |
| [The `hub` root](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/hub) and [its tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/hub/tests/hub.tftest.hcl) | Real, in this repository |
| [CMP, Section 8, Network Architecture and Segmentation](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#8-network-architecture-and-segmentation) | Real, in this repository |
| The out-of-band network’s cabling records at each site | Notional, would exist in a live system |

## How It Was Verified

- The segment check confirms no segment, spoke, or site range overlaps, and the high-risk classes and out-of-band networks are isolated. It also confirms each data lake zone is reachable only from its own team, and the rule base and hub agree with the plan. Its test rejects six broken plans. They run in the Validate infrastructure workflow.
- The hub’s tests confirm its management interfaces never forward traffic.
