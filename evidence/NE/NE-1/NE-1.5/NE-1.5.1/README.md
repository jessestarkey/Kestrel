# NE-1.5.1: Communication Requirements Mapping

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-19, on the demo clock |
| Story | [NE-1.5](https://github.com/jessestarkey/Kestrel/issues/341) |
| Issue | [#342](https://github.com/jessestarkey/Kestrel/issues/342) |
| Performed by | Platform Team, with each team's lead |
| Approved by | Configuration Control Board |
| Controls supported | AC-4 (partial) |

## What Was Done

KESTREL maps the communication each workload legitimately needs as its approved-flow baseline. The rule base already governs traffic between segments, so the baseline covers traffic inside them. It records the flows between each spoke's subnets, the apps in each cluster with the flows each app needs, and the contracts between the data center's endpoint groups. Every flow and app names the system description component it serves.

Apps are mapped one per namespace, not one per team. Twenty apps are mapped across seven clusters, from the analyst portal and LLM analyst assistant to the CI runners and the vulnerability monitor. Ten contracts join the data center's eleven endpoint groups, following the segment plan's reachability.

Mapping the data lake flows showed that three rule base rules reached the whole data lake range rather than one team's zone. The rules for F4, F8, and F23 are narrowed so each mission team reaches only its own zone and the shared report zone, and only the ML training zone reaches ML Dev/Test. The baseline is documented in CMP Section 8.

## Artifacts

| Artifact | Kind |
|---|---|
| [The approved-flow baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/flows.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_flows.py), and [its test of broken baselines](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_flows.py) | Real, in this repository |
| [The rule base](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml), with the data lake rules narrowed to each zone | Real, in this repository |
| [CMP, Section 8](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#8-network-architecture-and-segmentation), version 0.15 | Real, in this repository |
| [Decision CCB-2027-063](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| Each team lead's review of its apps' flows | Notional, would exist in a live system |

## How It Was Verified

- The flow check confirms every spoke the landing zone builds is mapped, every flow names subnets the spoke has, and every flow and app names a component in the system description.
- It confirms an app reaches another segment only where a rule base allow rule covers it. No flow, app, or contract may join Mission Team 1 to Mission Team 2 or take a dev/test app to a prod destination.
- A test proves 14 broken baselines are rejected, and the rule base and segment checks still pass with the narrowed rules. All run in the Validate infrastructure workflow on every change.
