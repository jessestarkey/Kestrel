# AP-3.5.1 The AI Red Team's Scoping Moves to the ISSM

> **Notional system.** KESTREL is fictional. This record shows how a program moves the scoping of an independent test away from the person who wrote the design under test.

| Field | Value |
|---|---|
| Finding | ASR-2030-01-F02, second part, from the annual security review |
| POA&M item | POAM-2030-026, milestone 2, due 2030-07-31 |
| Moved | 2030-07-29, on the demo clock |
| Decided by | Marcus Oyelaran, ISSM, with Jordan Ellery, PMO ISSE |
| Registers | [`red-team.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/red-team.yaml) and its check, [`check_red_team.py`](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/check_red_team.py) |
| Plan | AI/ML Security Plan, Section 3, Red teaming |

## The Finding

ASR-2030-01-F02 found that the PMO ISSE scoped the AI red team and received its reports. The PMO ISSE also wrote the AI design the red team attacks. The penetration test record already keeps that separation, since the ISSM scopes every penetration test (CA-8(1)).

## The Choice

Milestone 2 of POAM-2030-026 offered two routes. The first moves the red team's scoping and reporting to the ISSM. The second keeps them with the PMO ISSE on a reason the ISSM approves.

On one hand, the PMO ISSE knows the AI use cases and the robustness register best. On the other hand, that knowledge is the reason the PMO ISSE should not scope a check on the design. The ISSM chose the first route, and the PMO ISSE agreed on 2030-07-29. The PMO ISSE still advises on each scope, and the ISSM approves it.

## What Changed

The change made on 2030-07-29 has four parts. First, the red team record names the ISSM as the scoping official, and its independence statement says the red team reports to the ISSM. Second, the stop rule sends the red team's call to the ISSM, who tells the PMO ISSE. Third, the check now fails a record the ISSM does not scope, and rules of engagement the ISSM did not approve. Fourth, the AI/ML Security Plan's red teaming paragraph says the same.

ROE-RT-2029-01, which the PMO ISSE approved on 2029-04-04, stays the record of RT-2029-01 as it was approved. The record's `scoping_moved` entry dates the move, so the check accepts a PMO ISSE approval only before 2030-07-29.

## How It Was Verified

The red team check passes the record as it now stands. Its test now rejects a record the PMO ISSE scopes, rules approved by anyone but the ISSM, and rules the PMO ISSE approves after the move. Tomás Herrera, ISSO, verified the change against the finding on 2030-07-31 for POAM-2030-026's closure.

## What Is Left to Others

The SADD design intent for AI-5.7 still says the PMO ISSE scopes each exercise, and it is rebuilt with the SADD. The plan's version and history rows belong to the board's record of the revision.
