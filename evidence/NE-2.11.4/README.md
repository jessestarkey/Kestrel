# NE-2.11.4: DPI Rule Tuning and False-Positive Management

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-2.11](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Fleet Operations, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4(4) (partial) |

## What Was Done

Command rule tuning is now a quarterly review, plus one after each maintenance window that changes launch equipment. Fleet Operations and the Security Team read every refused, tuned, and fallback session, and file the review under `infra/network/dpi-tuning/`. A template sets what each review records.

A review may settle a command under tuning, narrow a role's allowed set, or fix a pattern. It may never add a command to a role's allowed classes, which takes a change under CMP Section 2. A new command runs in detection mode until a review decides it, so a false positive never halts a launch. CMP Section 11 states these rules.

The command check fails when a command under tuning outlives its review quarter, or when the first review, due 2029-03-31, is not filed. The first cycle is scheduled for the first quarter of 2029.

## Artifacts

| Artifact | Kind |
|---|---|
| [The tuning review template](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/dpi-tuning/TEMPLATE.yaml) | Real, in this repository |
| [The command register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-commands.yaml), tuning section, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_ot_commands.py) | Real, in this repository |
| [The CMP, Section 11](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#11-traffic-inspection-tuning) | Real, in this repository |
| The first quarterly review | Notional, due 2029-03-31 |

## How It Was Verified

- The command check confirms the cadence is quarterly and no tuning review is overdue on the demo clock.
- Its test rejects a review quarter already passed, a command under tuning with no review, and an overdue first review.
