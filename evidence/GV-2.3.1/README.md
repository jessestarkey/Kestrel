# GV-2.3.1: Baseline Security Awareness Training

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [GV-2.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (ISSM), with IT Operations |
| Approved by | ISSM Marcus Oyelaran, recorded in [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AT-1 (partial), AT-2 (full), AT-2(2) (full), AT-2(3) (full), AT-2(4) (full) |

## What Was Done

The Security Team set KESTREL's baseline training in Section 1 of the new Security Awareness and Training Procedures. Every user completes the DoD Cyber Awareness Challenge and DoD's mandatory CUI training on Joint Knowledge Online before the account is enabled, and every 12 months after. DoD writes both courses, so KESTREL tracks them and writes none of their content. The Cyber Awareness Challenge carries the recognition of insider threat indicators, social engineering, social mining, suspicious communications, and anomalous system behavior.

KESTREL adds one short briefing on what DoD's courses cannot know, namely where to report at KESTREL. Every user completes it on the training page before any role is provisioned. The courses, their cycles, and their topics are kept in the training register, and the enterprise email delivery recorded beside this file carries each reminder to the person's organizational address.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Security Awareness and Training Procedures](https://github.com/jessestarkey/Kestrel/wiki/Security-Awareness-and-Training-Procedures), Section 1 | Real, in this repository |
| [The training register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/training.yaml) | Real, in this repository |
| [The training check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_training.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_training.py) | Real, in this repository |
| [The enterprise email delivery record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV-2.3.1/delivery-enterprise-email.md) | Notional, labelled as such |
| The KESTREL Security Reporting Briefing on the Confluence training page | Notional, would exist in a live system |

## How It Was Verified

- The check fails if a DoD course names a KESTREL owner, falls due after the account is enabled, or repeats less than every year.
- It fails if the DoD courses together leave out any of the five AT-2(2), AT-2(3), and AT-2(4) topics, or if KESTREL's briefing teaches no reporting path.
- Its test rejects 26 broken registers, and the procedures page must name every course for the check to pass.
