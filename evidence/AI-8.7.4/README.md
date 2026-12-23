# AI-8.7.4: Tool Gateway Mediation and Execution Integrity

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-8.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Ingrid Solberg, ML Team lead, with Tomás Herrera, ISSO |
| Approved by | [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-25 (partial) |

## What Was Done

The planning tool gateway signs each approved request with an ES384 key only its identity can use. The signature covers the session, action, tool, parameters, delegation, a fresh nonce, and an expiry one minute out.

Each tool's executor verifies the signature, the tool, and the expiry, and refuses a nonce it has seen, so no request runs unsigned, altered, late, or twice. The gateway fails closed when the policy service cannot answer.

The coding agent's sandbox policy now splits a command at a lone ampersand and a newline as well as the other separators. Before, an approved command could carry a second one after either.

## Artifacts

| Artifact | Kind |
|---|---|
| [The action contracts, with the signing settings and mediation paths](https://github.com/jessestarkey/Kestrel/blob/main/infra/agent-tools/contracts.yaml) | Real, in this repository |
| [The planning tool gateway](https://github.com/jessestarkey/Kestrel/blob/main/infra/agent-tools/gateway.py) | Real, in this repository |
| [The tool executor](https://github.com/jessestarkey/Kestrel/blob/main/infra/agent-tools/executor.py) | Real, in this repository |
| [The coding agent sandbox policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/coding-agent/sandbox.rego) | Real, in this repository |
| [AISP Section 2, Agent tool calls](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#2-model-selection-component-vetting-and-third-party-api-governance) | Real, in this repository |

## How It Was Verified

- [The gateway test](https://github.com/jessestarkey/Kestrel/blob/main/infra/agent-tools/test_gateway.py) confirms the executor refuses altered, misdirected, replayed, unsigned, and expired requests.
- [The agent tools check](https://github.com/jessestarkey/Kestrel/blob/main/infra/agent-tools/check.py) rules (5) and (6) hold the signature settings to the executor and require mediation paths for every acting agent.
- `opa test infra/policy/coding-agent` denies commands chained with a lone ampersand or a newline.
