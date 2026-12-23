# ID-3.3.8: Agentic Session Timeout and Forced Termination

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-3.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Mission Team 2 and the Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-12 (partial) |

## What Was Done

Both acting agents now hold their sessions to the agent register through one [session guard](https://github.com/jessestarkey/Kestrel/blob/main/infra/agent-tools/session_guard.py), run by the planning tool gateway and the coding agent's analyzer. A session ends at 30 minutes, however often its credential is re-minted.

A session is suspended at three denied actions, before the kill switch's signal at five, and at once when it asks for an action its registration does not hold. A timed-out session resumes only on its own operator or developer, and a suspended one only on an ISSO.

Each end, suspension, and resumption is an agent record, and a resumption names the person. The logging schema gained the session-suspended and session-resumed actions, and a Splunk detection raises each suspension to the ISSO on duty. AMP Section 7 records the limits and their annual review.

Items to confirm on a live system:
- The 30-minute limit and the three-denial threshold against the first operator and developer sessions.

## Artifacts

| Artifact | Kind |
|---|---|
| [The agent register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/agents.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_agents.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_agents.py), sessions section | Real, in this repository |
| [The session guard](https://github.com/jessestarkey/Kestrel/blob/main/infra/agent-tools/session_guard.py) | Real, in this repository |
| [The planning tool gateway](https://github.com/jessestarkey/Kestrel/blob/main/infra/agent-tools/gateway.py) and [the coding agent analyzer](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/analyzer.py) | Real, in this repository |
| [The agent identity detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/agent-identity.yaml) | Real, in this repository |
| [AMP Section 7](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#7-session-and-risk-based-access), AI agent sessions | Real, in this repository |

## How It Was Verified

- The gateway test and [the analyzer test](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/test_analyzer.py) end a session past 30 minutes, suspend at three denials and at an unregistered action, refuse the wrong person's resumption, and log the right one with the person.
- The check rejects a session longer than the AMP allows, a suspension at the kill switch's own count, an operator resuming a suspension, and limits no code enforces.
