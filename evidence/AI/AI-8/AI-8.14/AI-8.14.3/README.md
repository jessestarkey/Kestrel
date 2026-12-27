# AI-8.14.3: Graduated Agent Containment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [AI-8.14](https://github.com/jessestarkey/Kestrel/issues/921) |
| Issue | [#1074](https://github.com/jessestarkey/Kestrel/issues/1074) |
| Performed by | Ingrid Solberg, ML Team lead, with the agents' owning teams |
| Approved by | [CCB-2027-175](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CP-12 (partial) |

## What Was Done

The mission-planning agent and the coding agent each have a containment level in the AI gateway, which their owning teams step up one level at a time. A warned agent is served with every call flagged. A rate-limited agent gets ten calls a minute, a read-only agent may draft text but any call offering tools is refused, and a suspended agent is refused outright. Termination ends the agent's sessions, and the Security Team or the CSSP suspends its identity through the playbook.

Three detections on the agents' tool-call records name the level each signal calls for: repeated policy denials, an unexpected sub-agent, and a flood of approval requests. Before an agent is suspended or terminated, a snapshot tool preserves its session's records and their hash for the incident record. The switch tool refuses a suspension that names no snapshot.

## Artifacts

| Artifact | Kind |
|---|---|
| [The rollback and kill-switch register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/kill-switch.yaml) | Real, in this repository |
| [The snapshot tool](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/agent_snapshot.py) | Real, in this repository |
| [The AI gateway model policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/ai-gateway/policies/model.xml.tftpl) | Real, in this repository |
| [The kill-switch detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/ai-kill-switch.yaml) | Real, in this repository |
| [AISP Section 7](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#7-deployment-risk-and-optimization-governance) | Real, in this repository |

## How It Was Verified

- [The kill-switch check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_kill_switch.py) holds the register to the gateway register, the application inventory, the response actions, the playbooks, the detections, the gateway root, and the AISP. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_kill_switch.py) breaks each rule and runs the tools on invented versions and sessions dated in 2099.
- The gateway root's OpenTofu tests confirm every model API and principal has a switch created off, each agent has a level created at none, and each API's policy reads them.
- The test proves a suspension without a snapshot is refused, and the snapshot counts a session's records and refuses an export that mixes sessions.
