# CO-4.2.4: Privacy Notice and Privacy Act Statement Provision

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [CO-4.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Privacy officer, with IT Operations for the service desk forms |
| Approved by | The DoD component privacy office, recorded in [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PT-5 (full), PT-5(2) (full) |

## What Was Done

The privacy officer set a notice at each of the four points where KESTREL collects personal information. The Account Enrollment request, the vendor sponsorship request, and the service desk portal each carry a Privacy Act statement on the screen where the information is entered. Each statement gives the four elements 5 U.S.C. 552a(e)(3) requires: the authority, the principal purpose, the routine uses, and whether disclosure is voluntary and its effect.

Each statement is generated from the collection's own findings in the assessment, so the statement and the assessment cannot disagree. Security telemetry is recorded from a person's actions rather than asked of them, so the DoD logon banner gives its notice instead of a statement. Incidental imagery asks nothing of anyone and is never retrieved by person, so it carries no notice, and the assessment records why.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Privacy Impact Assessment](https://github.com/jessestarkey/Kestrel/wiki/Privacy-Impact-Assessment), Section 4 | Real, in this repository |
| [The page generator](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/wiki.py), which builds each statement | Real, in this repository |
| [The DoD logon banner](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/banner/dod-notice-and-consent.txt) | Real, in this repository |
| The statements on the request forms in Jira Service Management | Notional, would exist in a live system |

## How It Was Verified

- The check fails if a collection asked of the person and retrieved by identifier has no Privacy Act statement, or if the Account Enrollment request type enrollment uses carries none.
- It fails if a statement lacks its disclosure, authority, or routine uses, or if a notice is defined that no collection uses.
- The text of 5 U.S.C. 552a(e)(3) was read at Cornell's Legal Information Institute to confirm the four elements.
