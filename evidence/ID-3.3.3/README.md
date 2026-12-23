# ID-3.3.3: External Tool-Provider Registration and Approval

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-3.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with Mission Team 2 and the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-9 (partial) |

## What Was Done

Every server that provides an agent's tools is now a reviewed entry in the agent register. Each records its operator, its declared catalog, the data it reaches, its trust terms, the reviewer, and an approval that expires within a year.

The [catalog tool](https://github.com/jessestarkey/Kestrel/blob/main/infra/agent-tools/catalog.py) builds each provider's full declared catalog for the reviewer, including every task description and parameter. It scans that text for the action contracts' instruction markers and for any tool another provider declares. Both catalogs scan clean.

Two providers are approved, both inside the boundary: the planning tool classes and the OpenHands action kinds. KESTREL admits no Model Context Protocol server and no peer agent, and the check fails a coding agent configuration that adds one.

## Artifacts

| Artifact | Kind |
|---|---|
| [The agent register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/agents.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_agents.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_agents.py), providers section | Real, in this repository |
| [The catalog tool](https://github.com/jessestarkey/Kestrel/blob/main/infra/agent-tools/catalog.py) | Real, in this repository |
| [AMP Section 4](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#4-account-lifecycle), AI agents | Real, in this repository |

## How It Was Verified

- The test finds instruction markers and another provider's tool name planted in a task description.
- The check rejects a provider outside the boundary and a Model Context Protocol server in the coding agent's configuration.
- OpenHands' V0 configuration reference was read for its mcp section and its keys, sse_servers, shttp_servers, and stdio_servers. It marks that section legacy, since current releases do not read it, so the check looks for the section in the pinned V0 configuration.
