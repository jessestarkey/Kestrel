# ID-3.3.2: Task-Scoped Credential Issuance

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

Each agent's task credential is now recorded in the agent register and held to its issuer. The planning agent's tasks run on the planning tool gateway's signature over each approved request, valid for 60 seconds. The coding agent's run on the developer's GitLab token for one repository, which the service holds and revokes at session end.

Neither credential reaches the model. The gateway and the tool executor hold the planning signature outside the agent's process, and the sandbox action policy denies every credential store, so the coding sandbox holds none. No agent holds a standing grant on any tool or store.

Items to confirm on a live system:
- That the agent's process never receives the binding key or a signed request, from a live session's memory capture during the first red team exercise.

## Artifacts

| Artifact | Kind |
|---|---|
| [The agent register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/agents.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_agents.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_agents.py), credentials section | Real, in this repository |
| [The planning tool gateway](https://github.com/jessestarkey/Kestrel/blob/main/infra/agent-tools/gateway.py) | Real, in this repository |
| [The coding agent's credentials](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/credentials.yaml) | Real, in this repository |

## How It Was Verified

- The check confirms each credential is held outside the model, grants nothing standing, and matches the lifetime its issuer sets.
- The test rejects a credential in the system prompt, a standing grant, and a credential that outlives its session.
