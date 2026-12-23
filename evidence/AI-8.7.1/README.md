# AI-8.7.1: Tool-Call Schema and Parameter Validation Against Action Contract

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-8.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Ingrid Solberg, ML Team lead, with Tomás Herrera, ISSO |
| Approved by | [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-15 (partial) |

## What Was Done

The action contracts name each operator task, the actions it authorizes, and each action's typed parameters, response schema, and safe default. The planning tool gateway asks OPA about every directive, and OPA refuses any action outside the task, any unknown or missing parameter, and any value outside its type.

A refused directive never reaches a tool. The gateway returns the action's safe default to the model, and it does the same when a tool's response breaks its schema or its size limit.

Every directive is logged as an agent tool-call record with its disposition, and free text is logged only as its length and digest. A Splunk detection sends each blocked call to the ISSO on duty.

## Artifacts

| Artifact | Kind |
|---|---|
| [The action contracts](https://github.com/jessestarkey/Kestrel/blob/main/infra/agent-tools/contracts.yaml) | Real, in this repository |
| [The tool-call policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/agent-tools/) | Real, in this repository |
| [The planning tool gateway](https://github.com/jessestarkey/Kestrel/blob/main/infra/agent-tools/gateway.py) | Real, in this repository |
| [The agent tool detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/agent-tools.yaml) | Real, in this repository |
| [AISP Section 2, Agent tool calls](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#2-model-selection-component-vetting-and-third-party-api-governance) | Real, in this repository |

## How It Was Verified

- `opa test infra/policy/agent-tools` passes the policy's tests, which allow contracted calls and deny calls outside the task or contract.
- [The agent tools check](https://github.com/jessestarkey/Kestrel/blob/main/infra/agent-tools/check.py) requires closed, bounded contracts and a safe default that matches each schema, and confirms the policy data matches the contracts. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/agent-tools/test_check.py) refuses 18 broken copies.
- [The gateway test](https://github.com/jessestarkey/Kestrel/blob/main/infra/agent-tools/test_gateway.py) confirms denials, unreachable policy, and bad responses each return the safe default.
