# ID-3.3.1: Agent Identity Registration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-3.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with Mission Team 2 and the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

Every AI agent in the use case inventory is now registered in the [agent register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/agents.yaml) as its own non-person identity. The mission-planning agent, the coding agent, and the alert triage assistant are the three, and the four other use cases are listed with the reason each is not an agent.

Each registration names the owning team, the use case and its board decision, the model, and the base identity. It also names the tasks, tools, and data sources, who may start a session, and a review date within a year. The non-person entity inventory lists each agent as its own kind, with the same owner and use case.

The planning agent, the planning tool gateway, and the coding agent each have an AKS workload identity in their own namespace, which the spoke roots build with no grant. The triage assistant has its host's Azure Arc managed identity. AMP Section 4 now describes the registration and its rules.

Items to confirm on a live system:
- The service accounts for the three AKS identities, annotated with each identity's client ID, when the agents are deployed.
- The triage host's Arc managed identity, and its client ID in the AI gateway's caller list.

## Artifacts

| Artifact | Kind |
|---|---|
| [The agent register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/agents.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_agents.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_agents.py) | Real, in this repository |
| [The non-person entity inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/workloads.yaml), agents and the three identities | Real, in this repository |
| [AMP Section 4](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#4-account-lifecycle), AI agents | Real, in this repository |
| The managed identities and federated credentials in the tenant | Notional, built when the spokes are applied |

## How It Was Verified

- The check confirms every use case is an agent or listed as not one, and that each agent's use case is approved and its inventory entry matches.
- The test rejects a use case left out or listed twice, an agent the inventory does not list, and an agent on a shared runner identity.
- The workload identity check passes with the three new identities.
