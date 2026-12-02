# DE-2.6.1: Web Application Attack Monitoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-10-07, on the demo clock |
| Story | [DE-2.6](https://github.com/jessestarkey/Kestrel/issues/1162) |
| Issue | [#1163](https://github.com/jessestarkey/Kestrel/issues/1163) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board |
| Controls supported | AU-12 (partial), SI-10 (partial) |

## What Was Done

The Application Gateway WAF sends every log to the security workspace: the firewall log with each matched rule and action, and the access log with every request it evaluated, not only the ones it blocked. The edge root sets this when it builds the gateway. API Management's logs reach the workspace through the logging initiative.

## Artifacts

| Artifact | Kind |
|---|---|
| [The DMZ edge](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/edge) | Real, in this repository |
| [`kestrel-log-api-management`](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/definitions/kestrel-log-api-management.json) | Real, in this repository |
| [The logging coverage check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/check_logging.py) and [its test of gaps](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/test_check_logging.py) | Real, in this repository |
| [CMP, Section 13, Detection and Alert Data Retention](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#13-detection-and-alert-data-retention) | Real, in this repository |
| [Decision CCB-2027-021](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The WAF records in Splunk | Notional, would exist in a live system |

## How It Was Verified

- The coverage check confirms the edge deploys its diagnostic setting, and API Management is covered by the initiative. They run in the Validate infrastructure workflow.
