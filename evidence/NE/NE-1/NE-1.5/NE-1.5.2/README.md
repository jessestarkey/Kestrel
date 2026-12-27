# NE-1.5.2: Allow and Deny Rules

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-19, on the demo clock |
| Story | [NE-1.5](https://github.com/jessestarkey/Kestrel/issues/341) |
| Issue | [#343](https://github.com/jessestarkey/Kestrel/issues/343) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | AC-4 (partial), SC-7(5) (partial) |

## What Was Done

KESTREL enforces the approved-flow baseline at three layers, each denying what it does not allow. Each spoke's NSG admits only Azure's platform needs, the mapped flows between the spoke's subnets, and the rule base's allow rules into the spoke, and its last rule denies the rest. The NSG rules are generated from the baseline and the rule base, so an NSG never admits a flow the hub firewall refuses.

Building the rules fixed a defect in the landing zone. Each NSG's deny-all rule at priority 4096 had overridden Azure's own rules for traffic within the virtual network and for load balancer probes. That would have blocked AKS node and pod traffic, the internal gateways' health probes, access to private endpoints, and the edge's Application Gateway. The NSGs now allow what Microsoft's AKS and Application Gateway documentation requires above the deny rule, and each cluster's pod range is stated in the baseline.

Each of the 20 mapped apps gets its own namespace, generated from the default-deny baseline and labeled with its team, environment, and payload vendor. Its policies allow only its mapped flows. In the data center, a new OpenTofu root builds the ACI fabric policy. It creates one endpoint group per segment in an enforced VRF, a contract for each mapped flow, and one external endpoint group that leads to the hub firewall.

## Artifacts

| Artifact | Kind |
|---|---|
| [The NSG rule and namespace builder](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/build_flows.py) and [the generated NSG rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/nsg-rules.yaml) | Real, in this repository |
| [The spoke module](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/modules/spoke/main.tf) and [its tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/spoke/tests/spoke.tftest.hcl) | Real, in this repository |
| [The per-app namespaces](https://github.com/jessestarkey/Kestrel/tree/main/infra/kubernetes/namespaces) | Real, in this repository |
| [The ACI root](https://github.com/jessestarkey/Kestrel/tree/main/infra/network/aci) and [its tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/aci/tests/aci.tftest.hcl) | Real, in this repository |
| [Decision CCB-2027-063](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The applied NSGs, namespaces, and APIC policy | Notional, would exist in a live system |

## How It Was Verified

- The flow check traces every NSG rule to a platform need, a mapped flow, or a rule base allow rule into the spoke, and confirms every namespace starts from the default-deny baseline. The builder's check fails if a generated file differs from the baseline.
- The spoke tests confirm, on all ten spokes, that load balancer probes and the cluster's own traffic are allowed and that only the last rule denies.
- The ACI tests confirm the VRF enforces policy, every segment has its own endpoint group, no contract crosses the vendor split, and every segment reaches the firewall through the one external group.
- The Azure CNI Overlay node and pod rules and the AKS cluster's behavior under them have not been confirmed on a real cluster.
