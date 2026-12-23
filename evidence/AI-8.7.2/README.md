# AI-8.7.2: Provenance-Gated Escalation to Human Approval

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-8.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Ingrid Solberg, ML Team lead, with Tomás Herrera, ISSO |
| Approved by | [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-4 (partial), AC-3(2) (partial) |

## What Was Done

The gateway traces each directive back to the content that produced it. A free-text parameter that repeats eight or more words of untrusted content, an identifier no validated response or operator request showed, or a directive after embedded instructions appeared is escalated rather than allowed.

An escalated directive waits for the operator to confirm it for up to five minutes, and runs only with the operator named in its approval. A directive OPA denies is never offered for confirmation. Missing provenance counts as traced.

A Splunk detection raises a session with repeated escalations, or any embedded instructions, to the ISSO on duty.

## Artifacts

| Artifact | Kind |
|---|---|
| [The action contracts, with the provenance rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/agent-tools/contracts.yaml) | Real, in this repository |
| [The tool-call policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/agent-tools/) | Real, in this repository |
| [The planning tool gateway](https://github.com/jessestarkey/Kestrel/blob/main/infra/agent-tools/gateway.py) | Real, in this repository |
| [The agent tool detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/agent-tools.yaml) | Real, in this repository |
| [AISP Section 2, Agent tool calls](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#2-model-selection-component-vetting-and-third-party-api-governance) | Real, in this repository |

## How It Was Verified

- `opa test infra/policy/agent-tools` confirms traced, unseen, and instruction-tainted directives escalate, and that a bad call is denied even when traced.
- [The gateway test](https://github.com/jessestarkey/Kestrel/blob/main/infra/agent-tools/test_gateway.py) confirms the tracing on a poisoned session and that an unconfirmed directive never runs.
- [The agent tools check](https://github.com/jessestarkey/Kestrel/blob/main/infra/agent-tools/check.py) rule (4) keeps tool responses and IL6 reports untrusted.
