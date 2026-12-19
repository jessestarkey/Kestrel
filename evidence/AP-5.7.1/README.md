# AP-5.7.1: Shadow/Undocumented API Discovery

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-5.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (Kendra Voss, ISSO) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-11(6) (partial), CM-7(1) (partial) |

## What Was Done

A discovery job now runs in the daily runtime audit. It reads 30 days of calls from Application Gateway's access log, API Management's gateway log, and the mesh sidecars' access logs, and matches every call that answered against the runtime API inventory. It raises a finding for a host no entry names, a route no schema declares, a retired version still answering, or a declared route unused for 30 days. Each finding names the owning team.

It reads a gRPC method from the call's path. A response of 404, 405, or 501 means the route does not answer, so it is not counted. The data center's COTS products are outside these logs, and a GraphQL operation name is not in any access log, so both limits are recorded in the inventory.

## Artifacts

| Artifact | Kind |
|---|---|
| [The discovery job](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/api_discovery.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/test_api_discovery.py) | Real, in this repository |
| [The runtime audit template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/runtime-audit.gitlab-ci.yml), with the api-discovery job | Real, in this repository |
| The [ASP](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 5, undocumented and retired routes | Real, in this repository |
| Each day's findings file | Notional, written by the scheduled job |

## How It Was Verified

- The discovery test passes 10 cases, among them an undeclared route, a wrong method on a declared path, a retired version, an unknown host, a refused route, a gRPC method, and an unused route sent to its owner.
- On a live system, the Platform Team confirms the mesh sidecars write JSON access logs and Container Insights collects them, since the column names were not confirmed for that table.
