# DE-2.7.1: Network Flow Logs Capturing

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-10-09, on the demo clock |
| Story | [DE-2.7](https://github.com/jessestarkey/Kestrel/issues/1166) |
| Issue | [#1167](https://github.com/jessestarkey/Kestrel/issues/1167) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | AU-12 (partial) |

## What Was Done

Every spoke's virtual network and the cloud hub's have a VNet flow log. Each records every flow inside the network and across it, with addresses, ports, protocol, byte and packet counts, and whether it was allowed, and no flow is sampled. The logs are written to Platform Prod's flow log storage and kept there 30 days, and traffic analytics sends them to the security workspace every 10 minutes.

The [logging root](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/logging/main.tf) builds the security workspace, its export to an Event Hub that the Splunk forwarders read over a private endpoint, and the flow log storage account. Network Watcher writes only to an account that admits trusted Azure services, so that account holds the one exemption from the public access policy, approved as CCB-2027-022. It still denies every other network, allows no address or subnet, and keeps its customer-managed key `flow-logs`. Rotating that key stops flow logs, so the daily key job turns each one off and on again after a rotation.

On premises, the Corelight sensors' connection records serve as the flow record, and ACI flow telemetry is not yet sent to Splunk.

## Artifacts

| Artifact | Kind |
|---|---|
| [The logging root](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/logging) and [its tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/logging/tests/logging.tftest.hcl) | Real, in this repository |
| [The spoke module's flow log](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/modules/spoke/main.tf) and [the hub's](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/hub/main.tf) | Real, in this repository |
| [The exemption register](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/exemptions.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/check_exemptions.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/test_check_exemptions.py) | Real, in this repository |
| [The plan rule allowing only the exempt account](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/opa/secure_config.rego) | Real, in this repository |
| [The flow log restart in the key job](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tasks/flow-log-restart.yml) and [the flow log list](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/flow_logs.py) | Real, in this repository |
| [CMP, Section 13, Detection and Alert Data Retention](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#13-detection-and-alert-data-retention) | Real, in this repository |
| [Decision CCB-2027-022](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The flow log files and traffic analytics records | Notional, would exist in a live system |

## How It Was Verified

- The logging root's tests confirm the account denies every network but trusted Azure services, keeps its key, and that the exemption relaxes only the one policy. Every spoke's test and the hub's confirm a flow log.
- The plan rule tests confirm an exempt account with an address rule, or a public account without its decision, is still denied.
- The exemption check confirms the decision is approved and the built exemption matches the register, and a test proves four broken registers are rejected. All of these run in the Validate infrastructure workflow on every change.
