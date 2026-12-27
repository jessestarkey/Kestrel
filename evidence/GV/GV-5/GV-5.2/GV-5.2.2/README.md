# GV-5.2.2: Security Implementation Plan Review and Approval

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold. The program manager's approval and the reviewers' comments are notional.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-27, on the demo clock |
| Story | [GV-5.2](https://github.com/jessestarkey/Kestrel/issues/1450) |
| Issue | [#1452](https://github.com/jessestarkey/Kestrel/issues/1452) |
| Performed by | PMO ISSE Jordan Ellery |
| Approved by | Program manager Dana Whitfield |
| Controls supported | None. The SADD declines every control for this outcome, since none covers product selection and rollout sequencing |

## What Was Done

Program manager Dana Whitfield approved the plan, as the authority who commits the engineering staff, contracts, and budget it assumes. The approval does not rest with the AO, who approves the SADD, or with the Configuration Control Board. The Governance Program Charter gives the board the governing plans and the changes that most shape the system, and this plan is neither.

Before approval, each party whose commitments the plan assumes reviewed the part that binds it:

- Chief engineer Ruth Castellanos and the performer's team leads reviewed each record's team, phase, and dependencies against their staffing.
- The contracting officer reviewed Section 6's contract vehicles, including the four contracts that need a new clause before award.
- The program's budget lead reviewed each funding line and each phase's funding status.
- ISSM Marcus Oyelaran reviewed the Phase 1 work the interim authorization to test depends on.

The approved plan is published in Confluence, and its records load into Jira, so the teams work to the approved sequence. The plan now also sets how a revision is approved. The program manager approves a revision that moves a phase, a team, a funding line, or a product. A product substitution that changes how a control is implemented goes through Security Impact Analysis and the Configuration Control Board first. A refresh of record status from the board needs no approval.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Security Implementation Plan's Approval section](https://github.com/jessestarkey/Kestrel/blob/main/docs/04-sip/index.md#approval) and its version history | Real, in this repository |
| [The SIP check](https://github.com/jessestarkey/Kestrel/blob/main/tools/sip/check.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/sip/test_check.py) | Real, in this repository |
| The program manager's signed approval and each reviewer's comments | Notional |

## How It Was Verified

- The SIP check fails an approving authority other than the program manager, and an approval that does not name the program manager in the appointment register.
- It fails an approval date that differs from the date of the history row recording the approval. Its test proves each.
