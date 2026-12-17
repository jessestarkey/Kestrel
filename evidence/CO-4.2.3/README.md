# CO-4.2.3: PIA Periodic Review/Reassessment on System Change

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [CO-4.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Privacy officer |
| Approved by | The DoD component privacy office, recorded in [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-8 (partial), PT-3 (partial) |

## What Was Done

Reassessment is wired to the Security Impact Analysis performed before each change, since privacy-relevant changes rarely arrive labeled as such. Every change touching the intake's privacy element goes to the privacy officer, who screens it and decides one of three outcomes. The outcomes are no change, an update to the assessment, or a new determination when a new purpose no longer fits the authority. The privacy officer also works through every collection each year, alongside the privacy charter's review.

The first screening closed the one referral already open. SIA-2026-0001 had referred the coding agent's persistent memory, whose user notes carry a developer's identity and preferences. The privacy officer decided an update: the notes are account records in one more store, so version 1.0 covers them under user account records before the change is fielded in Phase 3. The SIA record's PIA screening row now records the result.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Privacy Impact Assessment](https://github.com/jessestarkey/Kestrel/wiki/Privacy-Impact-Assessment), Section 3 | Real, in this repository |
| [SIA-2026-0001](https://github.com/jessestarkey/Kestrel/wiki/SIA-2026-0001-Coding-Agent-Memory), its documentation updates table | Real, in this repository |
| [The Security Impact Analysis classification](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/sia_classification.yaml) | Real, in this repository |
| [The assessment check](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/check.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/test_check.py) | Real, in this repository |

## How It Was Verified

- The check fails if the assessment is reviewed less than every 12 months, or if the CCSD, the retention schedule, or the assessment itself falls outside the intake's privacy element.
- It fails if a screening cites an SIA record that was never filed, decides something other than the three outcomes, or leaves the record's PIA screening row pending.
