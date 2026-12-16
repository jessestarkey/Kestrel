# AP-1.3.4: Security Requirements Sign-Off and Baseline

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-1.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | PMO ISSE Jordan Ellery |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-8 (partial) |

## What Was Done

The Security Team, the Platform Team lead, the mission team leads, and ML lead Ingrid Solberg reviewed the requirement set. The Configuration Control Board approved it as baseline 1.0, recorded with a digest of the requirements.

A later change to any requirement changes the digest. The check then fails until the change is recorded with its approver and decision, so no requirement is added, weakened, or dropped without sign-off.

## Artifacts

| Artifact | Kind |
|---|---|
| [The requirements file](https://github.com/jessestarkey/Kestrel/blob/main/tools/requirements/requirements.yaml), its baseline | Real, in this repository |
| [The ASP](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 2, Sign-off and baseline | Real, in this repository |
| The board decision | Notional |

## How It Was Verified

- The check recomputes the digest and fails when it differs from the latest approved baseline or change.
- Its test proves that an unrecorded edit fails and a recorded one passes.
