# DI-5.4.1: Vulnerability Scanning

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-07, on the demo clock |
| Story | [DI-5.4](https://github.com/jessestarkey/Kestrel/issues/293) |
| Issue | [#294](https://github.com/jessestarkey/Kestrel/issues/294) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | RA-5 (partial), RA-5(2) (partial), RA-5(5) (partial) |

## What Was Done

Two Tenable Security Center (ACAS) scanners run authenticated scans on the plugin feed from the DISA ACAS distribution, updated daily. The general scanner sits in a new data center segment, dc-vulnerability-scanning, and scans every host outside Tier 0 at both sites, in the IT/OT DMZ, and in the VDI spoke. The Tier 0 scanner sits in the Tier 0 segment and scans only Tier 0 at both sites.

Each scanner reads its scan accounts from its own CyberArk safe through the Central Credential Provider for each scan. KESTREL-ScanTier0 is a Tier 0 safe, and KESTREL-Scanning is a Tier 1 safe. The firewall rule base denies the general scanner Tier 0 at both sites before any rule lets it scan, and lets the Tier 0 scanner reach Tier 0 only. The system description adds the scanners as a component and their scans as flow F48.

AKS nodes are not scanned by ACAS. Microsoft builds and patches the node images, which AKS upgrades on the cluster's schedule, and the pipeline scans every container image. Findings are ranked and remediated in Security Center under the VPMP. They are not sent to Splunk yet, because the planned Splunk volume already stands at the 80 percent planning limit of its license.

## Artifacts

| Artifact | Kind |
|---|---|
| [The endpoint coverage baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/coverage.yaml), its scanners and each class's scanner | Real, in this repository |
| [The scanning segment](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/segments.yaml) and the [F48 firewall rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml) | Real, in this repository |
| [The two scan safes](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/privileged.yaml) | Real, in this repository |
| [The system description](https://github.com/jessestarkey/Kestrel/blob/main/docs/01-system-description.md), its scanner component and flow F48 | Real, in this repository |
| [Decision CCB-2027-075](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) | Real, in this repository |
| Security Center's scan policies, repositories, and first scan results | Notional, would exist in a live system |

## How It Was Verified

- The endpoint coverage check fails if a Tier 0 class is scanned by the general scanner, if a scanner's safe is at the wrong tier, or if an unscanned class gives no reason.
- It fails if the rule base lets the general scanner reach Tier 0 at either site, or lets the Tier 0 scanner reach beyond Tier 0. Its test rejects 17 broken cases, each for its own reason.
- The rule base, segment, and privileged access checks pass with the new segment, rules, and safes.
