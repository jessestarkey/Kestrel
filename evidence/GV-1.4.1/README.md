# GV-1.4.1: Committee Charter and Membership Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [GV-1.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (program manager) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PM-29 (partial) |

## What Was Done

The steering committee now has a charter, held as data so the charter and its tables cannot differ. It states the committee's purpose and its standing membership by position: the program manager in the chair, the chief engineer as alternate, the PMO ISSE, the ISSM, the eight team leads, and the intelligence mission leads. A quorum needs the chair or the alternate, the PMO ISSE, the ISSM, and half the team leads.

The charter names five authorities the AO keeps, so the committee never decides something that would later have to be unwound. These are accepting AO-level risk, the authorization decision, the boundary, the CCSD's categorization and tailoring, and the PMO ISSE's delegation. It also names the committee's relationship to six other forums: the AO, the Configuration Control Board, the AI/ML Governance Review Board, the SCRM team, the weekly remediation forum, and the risk register's quarterly review. At its first meeting, the committee adopted the charter and sent it to the AO for concurrence, and ratified the Configuration Control Board's 2027 charter.

## Artifacts

| Artifact | Kind |
|---|---|
| [The steering committee register](https://github.com/jessestarkey/Kestrel/blob/main/tools/governance/steering.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/governance/check_steering.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/governance/test_check_steering.py) | Real, in this repository |
| [Governance Program Charter, Section 3](https://github.com/jessestarkey/Kestrel/wiki/Governance-Program-Charter#3-security-governance-and-steering-committee), with tables written by [wiki.py](https://github.com/jessestarkey/Kestrel/blob/main/tools/governance/wiki.py) | Real, in this repository |
| The AO's concurrence | Notional |

## How It Was Verified

- The check fails on a member named as a person rather than a position, a chair or quorum position that is not a member, a missing list of AO-retained authorities, and a meeting without quorum. Its test rejects each.
- `wiki.py --check` confirms Section 3's tables match the register.
