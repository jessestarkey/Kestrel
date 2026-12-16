# AP-2.17.1: Default-Deny Network Policy Validation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-01, on the demo clock |
| Story | [AP-2.17](https://github.com/jessestarkey/Kestrel/issues/566) |
| Issue | [#567](https://github.com/jessestarkey/Kestrel/issues/567) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-090](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-4 (partial), SC-7(5) (partial) |

## What Was Done

Each team's namespace is generated from the approved flow map, with a policy that denies all traffic both ways and the policies that allow its mapped flows. The pipeline's manifest gate now runs Conftest over each release beside those namespaces. A release fails when:
1. a workload has no namespace, or lands in one without an approved default-deny policy
2. it carries a network policy the flow map does not hold, or one that differs from the approved copy
3. it carries a namespace or a Cilium policy of its own

At admission, Gatekeeper refuses a pod in a team namespace that no longer holds a default-deny policy. It reads the namespaces and network policies it syncs from the cluster. The rule went into the runtime baseline as its eighteenth setting.

Items to confirm on a live system:
- Gatekeeper syncing namespaces and network policies before it judges a pod.
- That only the Platform Team's pipeline identity may delete a network policy, since admission does not see the deletion.

## Artifacts

| Artifact | Kind |
|---|---|
| [The network policy rules](https://github.com/jessestarkey/Kestrel/tree/main/infra/policy/network), with OPA tests, and [the gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/policy-gate.gitlab-ci.yml) | Real, in this repository |
| [The admission rule](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/admission/policies/templates/default-deny.yaml), with Gator tests, and [the sync setting](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/admission/sync.yaml) | Real, in this repository |
| [The check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/network/check.py), with its test of broken settings | Real, in this repository |
| [The runtime baseline, version 1.1](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/runtime-baseline/baseline.yaml) | Real, in this repository |
| The first refused release and pod | Notional |
