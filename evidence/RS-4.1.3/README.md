# RS-4.1.3: IRP Periodic Review and Revision

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RS-4.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (ISSM) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-8 (partial) |

## What Was Done

The ISSM held the IRP's first periodic review ahead of its annual date of 2029-02-03. The business impact analysis had been confirmed and the runbooks written, so the plan needed revising before its full approval. Priya Raman as ISSO, the ML lead, Fleet Operations' operations lead, and the CSSP's liaison took part.

## Findings

| Finding | Section | Correction |
|---|---|---|
| The asset ratings were called provisional, though the business impact analysis was confirmed on 2028-08-04 | 2 | Removed, and the section points to the classification register |
| The ground segment's configuration was rated mission-essential, though flight control cannot run without it | 2 | Rated mission-critical |
| DNS, the vulnerability monitor, the backup repository, and the evidence store had no stated response commitment | 2 | Each now sits under its level |
| The AI incident table had no lost aircraft | 2 | Added at severity 1, with every type tied to its runbook |
| Section 8 said advisories land automatically, with no mechanism described | 8 | Added the advisory pull and the assistance request |
| The appendix said no runbook was written | Appendix | Points to the written runbooks |
| The review section did not say the runbooks are reviewed with the plan, or where findings are kept | Periodic Review | Added both, and how exercise items are absorbed between reviews |

The review record keeps each finding and its correction, and a check requires every runbook to carry the latest IRP version a review read. The next annual review stays scheduled as a recurring cycle, due by 2029-02-03.

## Artifacts

| Artifact | Kind |
|---|---|
| [The IRP review record](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/irp-reviews.yaml), checked by [the response check](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/check.py) | Real, in this repository |
| [The IRP](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan), with each correction above | Real, in this repository |
| The annual review's issue on the board | Notional, scheduled through the recurring cycles |

## How It Was Verified

- The response check confirms the review read a version the IRP's history records, every finding names its correction, the IRP lists every trigger, and every runbook carries the latest version reviewed.
- Its test rejects a review of a version never issued, a finding with no correction, a trigger the IRP does not list, and a runbook older than the latest review.
- The criticality, CSSP, and business impact checks all pass on the revised IRP.
