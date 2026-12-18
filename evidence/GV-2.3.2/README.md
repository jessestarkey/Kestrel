# GV-2.3.2: Simulated Social Engineering Exercise

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-11, on the demo clock |
| Story | [GV-2.3](https://github.com/jessestarkey/Kestrel/issues/1384) |
| Issue | [#1386](https://github.com/jessestarkey/Kestrel/issues/1386) |
| Performed by | Security Team (ISSM) Marcus Oyelaran, with IT Operations |
| Approved by | Configuration Control Board, [CCB-2027-137](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AT-2(1) |

## What Was Done

KESTREL now tests what its baseline training teaches twice a year, and aims follow-up training at the people and teams each round catches.

- **Phishing, inherited.** KESTREL runs no enterprise email of its own for its people. The parent organization and the performer each phish their own staff and now return per-person results for KESTREL's people, keyed by DoD ID number.
- **Pretext, KESTREL's own.** The Security Team poses as an administrator who has lost a card and asks the service desk for a reset or a group change. This tests the verification Service Desk Identity Verification teaches, against the attack that reaches KESTREL's accounts most directly.
- **Follow-up.** The [follow-up decider](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/exercise_followup.py) assigns a KESTREL-written refresher within 14 days to each person who fails. A person who fails two rounds in a row goes to their team lead and the ISSM. A team past 10 percent failure, with at least five people tested, gets a briefing within 30 days.
- **No suspension.** A missed refresher escalates to the team lead and the ISSM. It does not suspend the account, since the baseline courses that gate access are still current.

Section 4 of the training procedures states the exercise, and the training register's `exercises` section holds its terms.

## Artifacts

| Artifact | Kind |
|---|---|
| [The exercise terms in the training register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/training.yaml), [the follow-up decider](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/exercise_followup.py), and [their check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_exercises.py) | Real, in this repository |
| [Security Awareness and Training Procedures, Section 4](https://github.com/jessestarkey/Kestrel/wiki/Security-Awareness-and-Training-Procedures#4-simulated-social-engineering-exercise) | Real, in this repository |
| [The parent organization's delivery](delivery-parent-phishing.md) and [the performer's delivery](delivery-performer-phishing.md) | Notional, would exist in a live system |
| Each round's results, refresher requests, and briefing records | Notional, would exist in a live system |

## How It Was Verified

- The check confirms every status is either phished or excused with a reason, and that each inherited round has its delivery record. It confirms KESTREL tests the service desk itself and that the procedures state each rule.
- Its test proves nine broken copies are rejected, and that the decider assigns refreshers, repeats, and briefings as the procedures say.
