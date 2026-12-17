# AP-1.4.8: Security Champion Program for Threat Modeling

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-07-18, on the demo clock |
| Story | [AP-1.4](https://github.com/jessestarkey/Kestrel/issues/494) |
| Issue | [#502](https://github.com/jessestarkey/Kestrel/issues/502) |
| Performed by | PMO ISSE, with each owning team |
| Approved by | Configuration Control Board, [CCB-2027-121](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since the outcome's claims rest on the methodology, the gate, and the backlog |

## What Was Done

[The champion register](https://github.com/jessestarkey/Kestrel/blob/main/threat-models/champions.yaml) names one Notional champion for each team that owns an intake record, except the Security Team, which is security engineering. Each champion spends a tenth of their time facilitating the team's sessions and giving each model a first pass before the gate.

A champion takes the PMO ISSE's 16-hour workshop, recorded through the Training Completion request type, then co-facilitates one model with the PMO ISSE. Designation follows once that model clears its gate, and the workshop is repeated every 12 months. All five champions are in training, so the PMO ISSE still does every first pass.

The escalation triggers are intake answers, so a record's path follows from its answers. Of the 16 records these teams own, 15 go to security engineering, and only Jira Software and Jira Service Management can take a champion's first pass.

## Artifacts

| Artifact | Kind |
|---|---|
| [The champion register](https://github.com/jessestarkey/Kestrel/blob/main/threat-models/champions.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/check_champions.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/test_check_champions.py) | Real, in this repository |
| [ASP Section 2](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#2-security-requirements-and-threat-modeling), Champions | Real, in this repository |
| Each champion's workshop completion record and their teams' capacity plans | Notional, would exist in a live system |

## How It Was Verified

- The check confirms one champion per building team, no security official as a champion, designation only after the workshop and a cleared model, and escalation triggers that name only real intake questions and options.
- Its test rejects 9 broken registers, such as a team with no champion and a trigger on an option intake never offers.
