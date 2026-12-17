# GV-5.5.3: Categorization Periodic Reassessment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING |
| Story | [GV-5.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Jordan Ellery, PMO ISSE |
| Approved by | The PMO ISSE, recorded in [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log). No level changed, so no AO concurrence was needed |
| Controls supported | RA-2 (partial) |

## What Was Done

The PMO ISSE reassessed the categorization on 2028-06-30 against CCSD 1.1 and the system as built. Confidentiality and integrity stay High and availability Moderate, and no adjustment was reopened. The review weighed every signed interconnection. The DNS threat feed and the paging service were signed after CCSD 1.1, but neither adds an information type or a value above the system's.

The review also found that the CCSD's Section 1 still lists ten interconnections and names neither, so it proposes a CCSD revision under GV-5.4.3 with no change to Section 4. Phase 1's IT/OT DMZ and site conduits add no interconnection. The availability adjustment rests on supportable four-hour objectives, which no restore has yet measured, so it is rechecked after the first restore tests. The categorization check now fails when a year passes without a reassessment, or when one skips a signed interconnection.

## Artifacts

| Artifact | Kind |
|---|---|
| [`categorization.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/categorization.yaml), the `reassessments` record | Real, in this repository |
| [The categorization check](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/check_categorization.py), rule (7), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/test_check_categorization.py) | Real, in this repository |
| [The interconnection register](https://github.com/jessestarkey/Kestrel/blob/main/tools/interconnections/agreements.yaml) | Real, in this repository |
| The proposed CCSD revision | Notional, awaiting GV-5.4.3 |

## How It Was Verified

- The categorization check passes, and its test rejects 15 broken records.
- The new cases reject a reassessment that skips an interconnection, one more than a year old, one over an older CCSD, and one with no findings.
