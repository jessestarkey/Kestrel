# AP-1.4.7: Threat-Model-Finding-to-Backlog Conversion

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-07-18, on the demo clock |
| Story | [AP-1.4](https://github.com/jessestarkey/Kestrel/issues/494) |
| Issue | [#501](https://github.com/jessestarkey/Kestrel/issues/501) |
| Performed by | PMO ISSE, with each owning team |
| Approved by | Configuration Control Board, [CCB-2027-121](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-15(2) (partial) |

## What Was Done

[The backlog script](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/backlog.py) reads each modeled application's gate run and risk tracking, and writes [the backlog](https://github.com/jessestarkey/Kestrel/blob/main/threat-models/backlog.json) as one item per ticket for import into Jira. Each item carries its owning team, its highest severity, its due date, and every finding it holds. A finding accepted under the Risk Acceptance Process becomes an item the PMO ISSE owns, due on the acceptance's expiration.

Converting the Confluence model found seventeen Medium findings with no owner, which the gate had left to the owning teams. Each now has a tracking entry, a Notional PLAT ticket, an owner, and a due date of 2028-12-26, within the ASP's 180 days. The result is 111 findings in 29 items.

Sixteen Elevated items have been past their 2028-03-31 due dates since spring. The script lists them rather than failing, and the PMO ISSE raises each with its owner.

## Artifacts

| Artifact | Kind |
|---|---|
| [The backlog script](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/backlog.py), [the backlog](https://github.com/jessestarkey/Kestrel/blob/main/threat-models/backlog.json), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/test_backlog.py) | Real, in this repository |
| The new tracking entries in [the Confluence model](https://github.com/jessestarkey/Kestrel/blob/main/threat-models/models/modular-apps-repo/confluence/08-risk-tracking.yml) | Real, in this repository |
| The Jira items PLAT-1240 to PLAT-1246 | Notional, would exist in a live system |

## How It Was Verified

- With `--check`, the script fails on any finding left only in the model, or a remediation without an owner from a KESTREL team or a due date. It also fails on a Medium item due more than 180 days out, a ticket with two owners, or an out-of-date backlog file.
- Its test rejects 8 broken ledgers. The threat model gate check still passes, with every new tracking entry matching a finding of the run.
