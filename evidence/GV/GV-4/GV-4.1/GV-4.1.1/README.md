# GV-4.1.1: AI/ML Use Case Discovery and Inventory Intake Process

> **Notional system.** KESTREL is fictional, and so are the people named here. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-11, on the demo clock |
| Story | [GV-4.1](https://github.com/jessestarkey/Kestrel/issues/1419) |
| Issue | [#1420](https://github.com/jessestarkey/Kestrel/issues/1420) |
| Performed by | PMO ISSE |
| Approved by | Ruth Castellanos, chief engineer |
| Controls supported | PM-5 (partial) |

## What Was Done

The inventory takes use cases from the application intake request, whose AI questions already route a request to AI use case intake. The check now fails if an intake request with an AI answer maps to no use case. The seven use cases the charter named were entered in the register, each with its sponsor, purpose, models, and what it can do, and each stays proposed until the review board decides it.

The first discovery sweep ran on 2027-12-11 against all three sources. The Resource Graph query found no Azure AI services, and no contract in the license register buys an AI product. Five owned products ship AI features, and each was checked against its vendor's documentation. GitLab Duo and Panorama's telemetry are switched off, the Splunk AI Assistant is not installed, Microsoft 365 Copilot is not licensed, and none was found for Jira and Confluence Data Center.

## Artifacts

| Artifact | Kind |
|---|---|
| [AI/ML Governance Charter Section 1](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Governance-Charter#1-aiml-use-case-inventory-and-risk-tiering), version 0.3 | Real, in this repository |
| [The use case register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/use-cases.yaml), standing in for the inventory's Jira project | Real, in this repository. The Jira project is Notional. |
| [The discovery record](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/discovery.yaml) and [the Resource Graph query](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/discovery.kql) | Real, in this repository. The sweep's results are Notional. |
| [The inventory check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check.py) | Real, in this repository |
| [Decision CCB-2027-058](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |

## How It Was Verified

- The inventory check passes, and runs in the Validate infrastructure workflow on every change, with a check that the charter's table matches the register. Its test runs the real inventory and two sound variants, which pass, and twenty-three broken copies, which each fail for their own reason.
- The check fails if an intake request with an AI answer maps to no use case, or if the OpenTofu code declares an AI service no model accounts for. It also fails if the firewall allows a vendor host for an AI feature that is switched off.
- Two settings are confirmed at each sweep, since the vendor pages leave them open: the label of GitLab's instance-wide off option, and whether Copilot Chat appears in the tenant without a license.
