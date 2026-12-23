# ID-3.3.4: Agent Tool/API Access Scoping

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-3.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with Mission Team 2 and the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-6 (partial) |

## What Was Done

Each acting agent's tools are now the actions its tasks authorize and no others, and the check fails any tool outside them. The planning agent holds the six actions of its two tasks, and the coding agent the action kinds its sandbox policy rules on.

The [right-sizing job](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/agent_scope.py) reads each day's export of dispatched tool calls. It proposes removing any registered tool an agent has not called in 90 days to the owning team, which decides within 30 days. A dispatched call to an unregistered tool is a finding for the ISSO. Right-sizing only removes reach.

Items to confirm on a live system:
- The daily Splunk export the job reads, once the agents' records reach the app index.

## Artifacts

| Artifact | Kind |
|---|---|
| [The agent register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/agents.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_agents.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_agents.py), tools and rightsizing sections | Real, in this repository |
| [The right-sizing job](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/agent_scope.py) | Real, in this repository |
| [AMP Section 4](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#4-account-lifecycle), AI agents | Real, in this repository |
| The daily tool-call export | Notional, produced once the agents run |

## How It Was Verified

- The test proposes a tool last used 120 days ago and a tool never used, proposes nothing before an agent has a registration date, and finds a call to an unregistered tool.
- The check rejects a tool no task authorizes and a requester bundle that approves nothing.
