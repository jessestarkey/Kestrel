# DA-1.7.3: Publicly Accessible Content Review

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DA-1.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (privacy officer) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-22 |

## What Was Done

KESTREL's only public content is its scope listing on the DoD Vulnerability Disclosure Program. The public content register records three things.

- **The poster.** The program manager designates Jordan Ellery, the PMO ISSE, as the only poster, after the public release, OPSEC, and foreign disclosure briefing.
- **The item.** PUB-001, the scope listing, is drafted in the repository. Nadia Kowalczyk, the OPSEC program manager, and Victor Alvarado, the foreign disclosure officer, cleared it. It is posted when the Vulnerability Disclosure Program enrolls KESTREL's endpoints.
- **The recheck.** Each posted item is rechecked at least every 12 months, and anything nonpublic found is removed and recorded.

A scan checks each item's text for CUI and dissemination markings, private addresses, internal host names, cloud identifiers, CCSD references, aircraft and payload detail, and the names of program staff.

## Artifacts

| Artifact | Kind |
|---|---|
| [The public content register](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/public-content.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/check_public.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/test_check_public.py) | Real, in this repository |
| [The scope listing](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/public/vdp-listing.md) | Real, in this repository |
| [DMP, Section 4](https://github.com/jessestarkey/Kestrel/wiki/Data-Management-Plan), generated in part by [plans.py](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/plans.py), Publicly accessible content | Real, in this repository |
| The designation memorandum and the reviewers' clearances | Notional, held in Confluence |

## How It Was Verified

- The check scans the listing and finds nothing nonpublic.
- Its test posts the item on dated reviews and rejects thirteen broken copies, among them a review after posting, an internal host name in the content, and a recheck past due.
