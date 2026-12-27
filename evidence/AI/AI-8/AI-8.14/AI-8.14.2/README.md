# AI-8.14.2: Kill-Switch Trigger Integration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [AI-8.14](https://github.com/jessestarkey/Kestrel/issues/921) |
| Issue | [#923](https://github.com/jessestarkey/Kestrel/issues/923) |
| Performed by | Ingrid Solberg, ML Team lead |
| Approved by | [CCB-2027-175](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CP-12 (partial) |

## What Was Done

The AI gateway now holds a kill switch for each of its three model APIs and each of its seven use case principals, as named values its root builds off. Each API's policy reads them on every call. A switched-off call is answered with status 503 and a safe mode header, and each use case falls back to the manual procedure the register names. The apply never resets a flipped switch.

The manual path is a switch tool the owning team runs under its own privileged activation, with the reason recorded. The automatic path trips an API into safe mode after twenty backend faults in a minute and holds it for five minutes. A detection raises each trip to the ML Team, and another keeps every switch in effect visible. Drift alerting and canary prompt testing will trip switches the same way once their monitors exist. The Security Team and the CSSP act only through the identity suspension playbook.

## Artifacts

| Artifact | Kind |
|---|---|
| [The rollback and kill-switch register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/kill-switch.yaml) | Real, in this repository |
| [The switch tool](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/kill_switch.py) | Real, in this repository |
| [The AI gateway root](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/ai-gateway/main.tf) | Real, in this repository |
| [The kill-switch detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/ai-kill-switch.yaml) | Real, in this repository |
| [AISP Section 7](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#7-deployment-risk-and-optimization-governance) | Real, in this repository |

## How It Was Verified

- [The kill-switch check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_kill_switch.py) holds the register to the gateway register, the application inventory, the response actions, the playbooks, the detections, the gateway root, and the AISP. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_kill_switch.py) breaks each rule and runs the tools on invented versions and sessions dated in 2099.
- The gateway root's OpenTofu tests confirm every model API and principal has a switch created off, each agent has a level created at none, and each API's policy reads them.
