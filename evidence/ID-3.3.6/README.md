# ID-3.3.6: Delegated Authority Attribution

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-3.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Mission Team 2, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-10 (partial) |

## What Was Done

Every planning agent call is now bound to the operator who started the session. The gateway refuses a call whose delegation chain does not start with that operator, end with the agent, and stay within two hops. It also refuses a directive for another task than the one the console's signed task record names.

The coding agent's actions carry the developer's delegation on every record, and a sub-agent it starts acts as the coding agent, under its parent's permissions, so it adds no hop. The kill switch's sub-agent detection uses the same depth of two.

KESTREL binds the delegation with its own signed records, not an Entra on-behalf-of exchange. Microsoft documents that flow's client authentication only by shared secret or certificate, and a stored secret would break the workload identity rule.

Items to confirm on a live system:
- The planning console's signature on each task record, when the console is built.

## Artifacts

| Artifact | Kind |
|---|---|
| [The agent register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/agents.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_agents.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_agents.py), delegation section | Real, in this repository |
| [The planning tool gateway](https://github.com/jessestarkey/Kestrel/blob/main/infra/agent-tools/gateway.py) | Real, in this repository |

## How It Was Verified

- The gateway test refuses a chain past the depth, a chain that does not start with the operator, and a directive outside the task record's task, and runs one inside it.
- The check rejects a deeper delegation.
- Microsoft's on-behalf-of flow documentation was read for its client authentication options.
