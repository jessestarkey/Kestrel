# GV-2.3.4: Training Completion Tracking and Enforcement

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [GV-2.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | IT Operations, with the Security Team (ISSM) |
| Approved by | ISSM Marcus Oyelaran, recorded in [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AT-4 (full) |

## What Was Done

IT Operations built completion tracking against the access roster, which is every anchored account in Active Directory outside the Disabled OU. People submit each certificate through the Training Completion request type, and IT Operations verifies it before resolving the request. A decider reads the roster and the verified records and makes five decisions: remind, suspend, open a Tier 0 task, restore, or report an account that never enrolled.

The enforcement playbook acts on those decisions daily. It disables a lapsed account and stamps it with the training hold, and it re-enables only an account carrying that stamp, so a departed account never returns through it. Enrollment now runs the same decider as a gate, and refuses to enable an account until both DoD courses are current. Completion records are kept with the access requests they gate, for 6 years after the account is terminated under the DMP.

## Artifacts

| Artifact | Kind |
|---|---|
| [The enforcement playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/enforce-training.yml) and [the enrollment gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/enroll-person.yml) | Real, in this repository |
| [The training decider](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/training_status.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_training_status.py) | Real, in this repository |
| [The playbook test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/training-enforcement.yml) | Real, in this repository |
| [The Security Awareness and Training Procedures](https://github.com/jessestarkey/Kestrel/wiki/Security-Awareness-and-Training-Procedures), Section 3 | Real, in this repository |
| The Training Completion records and the job history in Ansible Automation Platform | Notional, would exist in a live system |

## How It Was Verified

- The decider's test proves 16 decisions, including a lapse on its last valid day, an unverified certificate, a Tier 0 lapse, a missing role curriculum, and a disabled account that is not on hold.
- The playbook test checks that a lapse disables and stamps the account, that a restore needs the stamp, that every token-bearing call keeps its token out of the log, and that enrollment runs the gate before enabling.
- The training check fails on a grace period, a weekly run, a Tier 0 lapse handled by the play, or a retention class the DMP lacks.
