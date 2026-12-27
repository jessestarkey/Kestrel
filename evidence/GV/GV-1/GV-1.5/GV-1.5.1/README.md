# GV-1.5.1: Board Charter and Membership Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-08-05, on the demo clock |
| Story | [GV-1.5](https://github.com/jessestarkey/Kestrel/issues/1365) |
| Issue | [#1366](https://github.com/jessestarkey/Kestrel/issues/1366) |
| Performed by | Chief engineer, with the PMO ISSE |
| Approved by | Program manager |
| Controls supported | CM-3 (partial) |

## What Was Done

The Governance Program Charter’s Section 4 charters the Configuration Control Board. It states the board’s purpose, its standing members by position, its quorum, what it approves, and when a change escalates to the steering committee or the AO.

The program manager approved Section 4 on 2027-01-06, before the board’s first decision. The charter named the steering committee as its approver, but the steering committee first meets in Phase 2. The program manager approves it until then, and the steering committee ratifies it at its first meeting.

## Artifacts

| Artifact | Kind |
|---|---|
| [Governance Program Charter, Section 4, Configuration Control Board](https://github.com/jessestarkey/Kestrel/wiki/Governance-Program-Charter#4-configuration-control-board), with its approval recorded | Real, in this repository |
| [The decision log check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ccb/check.py) and [its test of broken logs](https://github.com/jessestarkey/Kestrel/blob/main/tools/ccb/test_check.py) | Real, in this repository |
| The program manager’s signed approval of Section 4 | Notional, would exist in a live system |

## How It Was Verified

- The decision log check confirms Section 4 is approved and that no decision predates it. They run in the Validate infrastructure workflow.
