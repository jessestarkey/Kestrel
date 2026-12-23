# AI-8.7.3: Sandboxed Tool-Call Execution Environment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-8.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Owen Pritchard, Platform Team lead, with Tomás Herrera, ISSO |
| Approved by | [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-39 (partial) |

## What Was Done

The agent-tools root builds one Container Instances group per tool class in Mission Team 2 Prod. Each runs with hypervisor isolation on a private address in the agent-tools subnet, with its own managed identity and customer-managed key.

Inside each group, the executor runs every call in a fresh process with its own scratch directory, a minimal environment, and CPU, memory, file size, and time limits from the contract. The scratch directory is removed after each call, so nothing carries from one call to the next.

A standing group per class was chosen over a group per call, since the clusters have no control plane path to create groups.

## Artifacts

| Artifact | Kind |
|---|---|
| [The agent-tools root](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/agent-tools/) | Real, in this repository |
| [The tool executor](https://github.com/jessestarkey/Kestrel/blob/main/infra/agent-tools/executor.py) | Real, in this repository |
| [The action contracts, with each tool class's limits](https://github.com/jessestarkey/Kestrel/blob/main/infra/agent-tools/contracts.yaml) | Real, in this repository |
| [The CMK register entry for the tool groups](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/cmk-register.yaml) | Real, in this repository |
| [AISP Section 2, Agent tool calls](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#2-model-selection-component-vetting-and-third-party-api-governance) | Real, in this repository |

## How It Was Verified

- The OpenTofu tests in the agent-tools root confirm each group is private, isolated, keyed, and on its own identity.
- [The agent tools check](https://github.com/jessestarkey/Kestrel/blob/main/infra/agent-tools/check.py) rule (3) holds each class to the subnet's flows, the resource limits, and the CMK register.
- [The gateway test](https://github.com/jessestarkey/Kestrel/blob/main/infra/agent-tools/test_gateway.py) confirms the executor's scratch directory is gone after a call.
