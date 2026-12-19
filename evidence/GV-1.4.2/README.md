# GV-1.4.2: Meeting Cadence and Decision-Authority Definition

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

The committee meets monthly, and between meetings the ISSM brings an urgent item to the chair, who calls an out-of-cycle meeting within two business days. A risk acceptance never waits for a meeting, since it goes straight to its authority under the Risk Acceptance Process.

The decision tiers cover risk, schedule, and cost. First, risk follows the risk charter's acceptance ladder, which governs on any conflict. The committee sets treatment priority and resourcing but accepts no risk, and it recommends to the AO each acceptance the ladder gives the AO. Second, the committee decides a slip of up to 30 days on a security deliverable, and recommends a longer one to the AO when the authorization depends on it. Third, it decides a reallocation of up to a Notional $250,000, and refers a larger one to the program manager's acquisition chain, since the AO decides no funding. Three things it may never decide: accepting risk, changing the CCSD, and overriding a Certification to Field decision.

## Artifacts

| Artifact | Kind |
|---|---|
| [The steering committee register](https://github.com/jessestarkey/Kestrel/blob/main/tools/governance/steering.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/governance/check_steering.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/governance/test_check_steering.py), its cadence and authority blocks | Real, in this repository |
| [Governance Program Charter, Section 3](https://github.com/jessestarkey/Kestrel/wiki/Governance-Program-Charter#3-security-governance-and-steering-committee), with tables written by [wiki.py](https://github.com/jessestarkey/Kestrel/blob/main/tools/governance/wiki.py) | Real, in this repository |

## How It Was Verified

- The check fails if the committee is given any risk acceptance authority, if the acceptance ladder no longer gives any band to the AO, or if the schedule or cost tier loses its threshold or its path above it. Its test rejects each.
