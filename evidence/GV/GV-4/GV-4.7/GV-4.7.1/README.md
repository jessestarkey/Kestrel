# GV-4.7.1: Assistant Scope Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-11-06, on the demo clock |
| Story | [GV-4.7](https://github.com/jessestarkey/Kestrel/issues/1662) |
| Issue | [#1663](https://github.com/jessestarkey/Kestrel/issues/1663) |
| Performed by | Marcus Oyelaran, ISSM, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-148](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None |

## What Was Done

Alert triage is the one AI assistant in KESTREL's security work today. Its scope is recorded on its use case, AIUC-006. The scope names what it reads, what it produces, and the function it supports under IRP Section 2.

The scope also names what the assistant may never do. It may not close or suppress a finding, change a severity, declare or close an incident, or run or approve a SOAR action. The coding agent and the analyst assistant are not security assistants, since neither supports a security function.

## Artifacts

| Artifact | Kind |
|---|---|
| [The use case inventory, AIUC-006](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/use-cases.yaml) | Real, in this repository |
| [AI/ML Governance Charter Section 7](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Governance-Charter#7-ai-assistance-in-security-functions) | Real, in this repository |

## How It Was Verified

- [The assistant check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_assistants.py) fails when an ISSM-sponsored use case has no scope, or when the scope lets the assistant close, suppress, or approve. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check_assistants.py) breaks each rule.
