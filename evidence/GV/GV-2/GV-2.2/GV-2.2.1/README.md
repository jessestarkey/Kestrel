# GV-2.2.1: Exception Request and Risk-Based Approval Workflow

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-06-30, on the demo clock |
| Story | [GV-2.2](https://github.com/jessestarkey/Kestrel/issues/1380) |
| Issue | [#1381](https://github.com/jessestarkey/Kestrel/issues/1381) |
| Performed by | Marcus Oyelaran, ISSM |
| Approved by | The government AO, for the charter's Section 5 and its delegation, recorded in [CCB-2027-118](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since the SADD maps no control to this outcome |

## What Was Done

The ISSM defined the Policy Exception request in Jira Service Management and the approval path behind it. The request records seven fields: the requirement departed from, the reason, the scope, the compensating measures, the end date, the owner, and the team the requirement blocks. A request missing its requirement or its end date is refused at intake, since either gap would change policy through the wrong channel. The ISSM scores the risk the exception creates. Approval then follows Risk Acceptance Process (`RK-1.4`), through an acceptance whose source kind is Policy exception, so the acceptance ladder the AO approved sets who decides.

Thus the PMO ISSE may approve a Very Low exception anywhere, and a Low one outside CCSD rows 6, 8, 10, and 13. The AO approves every other exception, and the team whose delivery the requirement blocks never decides it. The risk acceptance check already enforces the ladder, the separation from the blocked team, and the one-year limit on each acceptance. The exception check adds the rules specific to an exception. It must name a document in the policy framework and the section it departs from. It must also cite a granted acceptance of the right kind, and end no later than that acceptance. No exception outside the tool registers has been requested yet, so the policy register is empty.

## Artifacts

| Artifact | Kind |
|---|---|
| [`register.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/exceptions/register.yaml), its `request` block and the policy register | Real, in this repository |
| [The exception check](https://github.com/jessestarkey/Kestrel/blob/main/tools/exceptions/check.py), rules (5) and (6), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/exceptions/test_check.py) | Real, in this repository |
| [The Governance Program Charter](https://github.com/jessestarkey/Kestrel/wiki/Governance-Program-Charter), Section 5 | Real, in this repository |
| [The Policy Exception Register](https://github.com/jessestarkey/Kestrel/wiki/Policy-Exception-Register) | Real, in this repository |
| The Policy Exception request type in Jira Service Management | Notional |

## How It Was Verified

- The check passes on the committed register and the charter's Section 5.
- Its test builds one valid policy exception on a notional acceptance. It rejects copies that name no framework document, or cite a refused acceptance or one of another kind. It also rejects copies that end after the acceptance, or carry an approval date other than the acceptance's decision.
