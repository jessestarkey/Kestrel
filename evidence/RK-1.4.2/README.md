# RK-1.4.2: Risk Acceptance Documentation and Expiration Tracking

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-27, on the demo clock |
| Story | [RK-1.4](https://github.com/jessestarkey/Kestrel/issues/1518) |
| Issue | [#1520](https://github.com/jessestarkey/Kestrel/issues/1520) |
| Performed by | ISSM Marcus Oyelaran |
| Approved by | Configuration Control Board, [CCB-2027-099](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-7 (partial) |

## What Was Done

Every granted acceptance is recorded in eMASS, and the register in the repository stands in for that record. Each entry carries the request's fields plus the ISSM's score, the deciding authority, the decision date, and a mandatory expiration no more than a year after the decision. It references its source finding rather than restating it, so a retested finding updates one record. The Risk Acceptance Process page shows the register as a generated table, with each acceptance's extension count and latest re-review.

The source shows the acceptance too. A threat model finding that is accepted takes the status accepted, cites the register ID as its ticket, and states its expiration. The three Confluence findings now do so, expiring on 2029-02-28, 2028-12-31, and 2028-06-30. The last of these matches the due date of PLAT-1219, which records the gateway's disposition and retires the acceptance.

Expirations surface before they pass. The check prints a notice for any acceptance expiring within 30 days, and fails on one past its expiration that is still marked granted. An expired acceptance becomes an open finding, and the register names the reopened finding or POA&M item that replaced it.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Risk Acceptance Process](https://github.com/jessestarkey/Kestrel/wiki/Risk-Acceptance-Process), Section 2 and the register table | Real, in this repository |
| [The risk acceptance register](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/acceptances.yaml) and [the page generator](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/wiki.py) | Real, in this repository |
| [The acceptance check](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/check_acceptances.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/test_check_acceptances.py) | Real, in this repository |
| The three acceptances in eMASS | Notional |

## How It Was Verified

- The check fails an expiration more than a year after its decision, an expired acceptance still granted, and an expired one that names nothing reopened. Its test proves each.
- It fails when a threat model finding's stated expiration differs from the register, and when any threat model finding is marked accepted with no granted acceptance behind it.
- The page generator's check fails if the register table on the page differs from the register.
