# AI-6.6.2: Rollback Readiness Sign-Off

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-6.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (PMO ISSE), with the ML Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

Each certification record now carries a rollback readiness sign-off by a certifying reviewer. It compares the measured cutover and safe-mode times with the recovery time the rollback register commits for the candidate's mission criticality. That is five minutes for a mission-critical model or use case and ten for a mission-essential one.

The sign-off is made against the committed time, never against the previous result, and the gate fails one signed against any other figure. A candidate whose cutover or safe-mode time exceeds it is signed not ready, which withholds promotion. It may be carried only under a granted acceptance in force. Any substitution of the representative environment is recorded on the sign-off as well as on the rehearsal.

No candidate has entered the gate, so no sign-off is recorded.

## Artifacts

| Artifact | Kind |
|---|---|
| [The certification register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/certification.yaml), rollback readiness rules | Real, in this repository |
| [The certification gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/certification_gate.py), readiness step | Real, in this repository |
| [The rollback and kill-switch register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/kill-switch.yaml), committed recovery times | Real, in this repository |
| Each candidate's signed readiness | Notional, after the first candidate |

## How It Was Verified

- The test fails a slow safe mode or a slow cutover signed ready, a sign-off against a looser time than the one committed, and a not-ready candidate recorded as certified.
- It fails a sign-off that drops the environment substitution.
- The check fails any mission criticality a model or use case carries that has no committed recovery time.
