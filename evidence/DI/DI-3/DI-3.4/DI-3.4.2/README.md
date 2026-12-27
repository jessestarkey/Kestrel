# DI-3.4.2: Secure Application Baselines

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-27, on the demo clock |
| Story | [DI-3.4](https://github.com/jessestarkey/Kestrel/issues/237) |
| Issue | [#239](https://github.com/jessestarkey/Kestrel/issues/239) |
| Performed by | Platform Team, with each product's owning team |
| Approved by | Configuration Control Board, [CCB-2027-098](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-2 (partial), CM-7 (partial) |

## What Was Done

The runtime baseline governed how KESTREL's own releases run, but the COTS products had no stated hosting baseline. A hosting baseline file now covers every record in the application inventory, seven first-party and eleven third-party.

First-party applications point to the runtime baseline and, on AKS, the namespace baseline. Their code-level controls stay with the Application focus area, not here. Each third-party product names its vendor's hardening guidance and the DISA STIG or SRG that fits it. Splunk takes the Splunk Enterprise STIG, Ansible Automation Platform the Automation Controller STIG, and Panorama the network device management STIG. The others take the Application Server SRG, and the web-facing ones also take the Web Server SRG.

Each product states four settings:
1. Where its management interface is reachable, which is only through the identity-aware proxy, the PAWs, or the out-of-band network.
2. Which sample content, demo data, and default pages are removed or never installed.
3. What happens to its built-in accounts, which are removed, renamed, or vaulted for break-glass.
4. The state of its debug modes and diagnostic endpoints.

A check ties the file to the application inventory. Every record must have one baseline and every baseline a record, and each product must name both vendor guidance and a DISA source. The runtime baseline it relies on must exist with a board approval. Its test proves that 7 broken copies of the file are rejected.

Payload Vendor B's conversion software, which the SADD names, has no inventory record yet. The file lists it as pending, so its baseline is written when the record is opened.

Items to confirm on a live system:
- Which STIG or SRG checklist the ISSOs assign each product in STIG Manager, and each product's first review.
- Each third-party product's settings against its baseline, as it is configured, and from Phase 2 under Platform Services and Application Configuration Monitoring.

## Artifacts

| Artifact | Kind |
|---|---|
| [The hosting baselines](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/hosting-baselines.yaml), with [their check](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/check_hosting.py) and its test | Real, in this repository |
| [The runtime baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/runtime-baseline/baseline.yaml) the first-party entries rely on | Real, in this repository |
| Each product's STIG Manager checklist | Notional |

## How It Was Verified

The check passes on the file and rejects each broken copy in its test. It reads the application inventory directly, so a new record without a hosting baseline fails the Validate infrastructure workflow.
