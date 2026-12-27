# AI-4.3.1: Training Cluster Network Isolation/Segmentation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-08-24, on the demo clock |
| Story | [AI-4.3](https://github.com/jessestarkey/Kestrel/issues/758) |
| Issue | [#759](https://github.com/jessestarkey/Kestrel/issues/759) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-132](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-7(5) (partial) |

## What Was Done

The training cluster has its own subnet in ML Dev/Test, with no route into any production spoke. The check now derives everything that can reach that subnet from the generated NSG rules, and fails on any source the training register does not admit.

Building that check found an undesigned route. Flow F27, which carries mission stage's inference calls, admitted the whole ML Dev/Test range, including the training subnet, so a scoring service could have reached checkpoints. F27 now reaches only the cluster and endpoint subnets, and the three stage namespaces' egress policies were regenerated to match.

The subnet now admits four sources: the platform's probes, Platform Prod's runners, the ML training zone, and the experimentation workspaces' test submissions. Each is listed in the register with its reason.

Items to confirm on a live system:
- The experimentation workspaces' route to the training subnet is still needed once jobs are submitted through the workspace API, owned by the ML Team, on the first cluster.

## Artifacts

| Artifact | Kind |
|---|---|
| [The rule base](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml) and [the flow map](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/flows.yaml) | Real, in this repository |
| [The generated NSG rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/nsg-rules.yaml) | Real, in this repository |
| The network section of [the training register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/training.yaml) | Real, in this repository |

## How It Was Verified

- The flow, rule base, and NSG checks pass with F27 narrowed, and the flow builder's check confirms the generated files match.
- The training check's test rejects a source the register does not admit, and an admitted source no NSG rule carries.
