# AP-2.10.4: Findings Tracking and Remediation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-2.10](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (Priya Raman, ISSO) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-11(4) (full), its flaw-tracking dimension |

## What Was Done

An adversarial finding left open at merge becomes a record in the findings directory and an APPSEC ticket. Its tier and due date come from the VPMP decision model, rather than a separate severity table. It closes only when a designated reviewer who did not write the fix re-reads the code and records the verification, since a plausible fix can leave the reasoning error intact.

No high-risk change has been reviewed yet, so the directory holds only its template.

## Artifacts

| Artifact | Kind |
|---|---|
| [The finding template](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/adversarial-findings/TEMPLATE.yaml) | Real, in this repository |
| [The review check](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/check_adversarial_review.py), rule 7 | Real, in this repository |
| The [ASP](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 4, tracking findings | Real, in this repository |
| Each finding's APPSEC ticket | Notional, opened as findings arise |

## How It Was Verified

- The review check confirms each finding's due date matches its VPMP tier and that a closed finding was re-reviewed by a designated reviewer other than the fixer.
- Its test rejects a wrong due date, a closure with no re-review, and a re-review by the person who wrote the fix.
