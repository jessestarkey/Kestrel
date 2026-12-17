# DI-4.2.2: Policy Scope and Enforcement

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-4.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-7 (partial) |

## What Was Done

The service restriction policy now fixes where it applies and what enforces it. Every cloud spoke and data center segment is placed under one or more asset types, as are the privileged access workstations and the VDI desktops. Fleet equipment joins from Phase 3, and the IL6 enclave is outside this boundary.

The policy names twelve enforcement points. Eleven are built today, from Windows Defender Firewall and firewalld on hosts to the NSGs, the service firewalls, cluster network policy, the shared rule base, the data center fabric, and the ground segment conduits. The twelfth is the manufacturer's service list for fleet equipment, planned for Phase 3.

The check fails an enforcement point whose file does not exist, an asset type with no built point, a spoke or segment left unplaced, and an NSG allow rule for a port no asset type in that spoke offers. Two NSG rule sets are exempt, each with its reason. CMP Section 6 now describes the scope and enforcement points.

Items to confirm on a live system:
- That each NSG rule in the live subscriptions matches the committed rule file.

## Artifacts

| Artifact | Kind |
|---|---|
| [The service restriction policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/service-restriction.yaml) | Real, in this repository |
| [The service restriction check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_service_restriction.py), with its test | Real, in this repository |
| [CMP, Section 6](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan) | Real, in this repository |
| [The NSG rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/nsg-rules.yaml) and [the segment plan](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/segments.yaml) | Real, in this repository |

## How It Was Verified

- The service restriction check confirms every spoke and segment is placed, each asset type has a built enforcement point, and each NSG allow port is offered in its spoke.
- Its test rejects an unplaced spoke, a missing enforcement file, and an NSG port no asset type offers.
