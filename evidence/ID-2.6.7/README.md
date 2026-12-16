# ID-2.6.7: Device Lock

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-2.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with Fleet Operations for the stations |
| Approved by | Configuration Control Board, through AMP version NEXT and CCB-PENDING |
| Controls supported | AC-11 (full), AC-11(1) (full) |

## What Was Done

Every KESTREL device locks after 15 minutes of inactivity, and on request. The Windows and RHEL 9 STIG roles set the lock, conceal the screen while locked, and require the card again to unlock, so a user cannot lengthen it. Windows hosts also lock when the smart card is removed. A privileged access workstation now locks after 10 minutes, the Tier 0 idle timeout. A ground control station does not lock while its aircraft is airborne, under CCSD tailoring action 2, and its lock arrives with the stations in Phase 3.

## Artifacts

| Artifact | Kind |
|---|---|
| [The session register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/sessions.yaml) | Real, in this repository |
| [The PAW baseline role](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/paw_baseline/tasks/main.yml) | Real, in this repository |
| [AMP version NEXT](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#7-session-and-risk-based-access), Section 7 | Real, in this repository |
| The applied lock settings on each device class | Notional, would exist in a live system |

## How It Was Verified

- [The session check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_sessions.py) fails if any device class locks later than 15 minutes, AMP Section 7 states another limit, the PAW lock differs from the Tier 0 idle timeout, or an exception is not the approved tailoring action. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_sessions.py) breaks each rule.
- The Ansible test `paw-settings.yml` confirms the PAW lock.
- Both run in the Validate infrastructure workflow.
