# GV-2.2.2: Exception Tracking and Expiration Enforcement

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-06-30, on the demo clock |
| Story | [GV-2.2](https://github.com/jessestarkey/Kestrel/issues/1380) |
| Issue | [#1382](https://github.com/jessestarkey/Kestrel/issues/1382) |
| Performed by | Marcus Oyelaran, ISSM |
| Approved by | The government AO, for the charter's Section 5, recorded in [CCB-2027-118](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since the SADD maps no control to this outcome |

## What Was Done

KESTREL already held exceptions in ten tool registers, each beside the rule it relaxes, such as the branch protection exceptions, the hardening waivers, and the threat prevention promotion extension. Each tool reads its own register, so moving the entries would have broken the gates that enforce their end dates. The ISSM therefore indexed the registers rather than replacing them. The index names each register's file, its list, its owning outcome, and the names its entries use for the common fields. One check then reads every entry from every register, together with the policy register for exceptions no tool holds, and applies the common rules.

The check has four rules for each active exception. First, it names an owner, an approver, and an end date, plus its reason and compensating measures or a decision that holds them. Second, it ends within a year of its approval, or within its register's own tighter limit. Third, it is not past its end on the clock, since at expiry the owner must remediate, re-justify, or escalate it. Fourth, one ending within 30 days is reported, and one already renewed once is reported for the steering committee before its next renewal. The check also scans every YAML file in `infra/` and `tools/` for exception-shaped lists, so a new tool register fails until it joins the index or is recorded as no exception. Sixteen such lists, such as board-approved STIG tailoring and scanner false positives, are recorded with the reason each is not an exception.

Three exceptions are active today. The branch protection exception for Payload Vendor A's SDK mirror ends on 2028-07-30 and has been renewed once, so its next renewal goes to the steering committee. The threat prevention promotion extension ends on 2028-07-31, and hardening waiver HW-001 ends on 2028-08-25. The [Policy Exception Register](https://github.com/jessestarkey/Kestrel/wiki/Policy-Exception-Register) page lists all three.

## Artifacts

| Artifact | Kind |
|---|---|
| [`register.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/exceptions/register.yaml), with the index of tool registers and the keys that are not exceptions | Real, in this repository |
| [The exception reader](https://github.com/jessestarkey/Kestrel/blob/main/tools/exceptions/exceptions.py), [the check](https://github.com/jessestarkey/Kestrel/blob/main/tools/exceptions/check.py), [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/exceptions/test_check.py), and [the page generator](https://github.com/jessestarkey/Kestrel/blob/main/tools/exceptions/wiki.py) | Real, in this repository |
| The `renewals` count on the branch protection exception, in [`branch-protection.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/branch-protection.yaml) | Real, in this repository |
| The expiry notices sent to each owner and approver from the check's report | Notional |

## How It Was Verified

- The check passes on the committed registers. On the clock date the batch lands, 2028-06-30, it reports the branch protection exception as ending within 30 days, with its next renewal for the steering committee.
- Its test rejects a missing register, a register dropped from the index, and an exception past its end or longer than a year. It also rejects one with no owner or compensating measures, and a policy exception renewed twice without the steering committee.
- It passes a notional exception ending within the notice period and confirms the notice names the steering committee.
