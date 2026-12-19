# AI-4.11.1: Misuse/Abuse Case Scenario Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-4.11](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | ML Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

The abuse case register holds eight training pipeline scenarios, each traced to a finding in a reviewed threat model's gate snapshot. Each states the attacker's position, the action attempted, and the failure condition named in advance.

Three insider cases were added: an engineer mounting an unscreened corpus, promoting an ungated checkpoint, and changing a run's hyperparameters after review. AISP Section 4's table holds the same eight rows, matched by content.

## Artifacts

| Artifact | Kind |
|---|---|
| [The abuse case register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/abuse-cases.yaml) | Real, in this repository |
| [The abuse case check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_abuse_cases.py) | Real, in this repository |

## How It Was Verified

- [The abuse case test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check_abuse_cases.py) rejects a case tracing to an unmodeled threat model or an absent risk, a case with no failure condition, and a register that differs from the AISP table.
