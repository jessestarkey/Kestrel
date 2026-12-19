# AP-2.10.1: Adversarial/Red-Team Code Review Process Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-2.10](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (ISSM Marcus Oyelaran) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-11(4) (full), its documented-process dimension |

## What Was Done

The ISSM defined the adversarial review process in ASP Section 4. A designated reviewer from outside the authoring team reads each high-risk change as an attacker would, working through the techniques the configuration lists. The ISSM designated three founding reviewers: Priya Raman and Tomás Herrera of the Security Team, and Jordan Ellery, who reviews the Security Team's own changes. Kendra Voss is in training, and a new reviewer is designated after three shadow reviews.

A merge request job fails until a designated reviewer from outside the authoring team approves and leaves a review note. The note names each criterion met, every attack attempted with its result, and any findings. Recording what was found sound shows coverage later. Any AI-assisted analysis a reviewer uses runs on a model hosted in ML Prod.

## Artifacts

| Artifact | Kind |
|---|---|
| [The adversarial review configuration](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/adversarial-review.yaml) | Real, in this repository |
| [The scope job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/adversarial_scope.py), [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_adversarial_scope.py), and [the template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/adversarial-review.gitlab-ci.yml) | Real, in this repository |
| [The review check](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/check_adversarial_review.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/test_check_adversarial_review.py) | Real, in this repository |
| The [ASP](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 4 | Real, in this repository |
| The kestrel/adversarial-reviewers group in GitLab | Notional |

## How It Was Verified

- The review check confirms every team has a designated reviewer from outside it, and that the ASP describes the criteria, the reviewers, and the record.
- The scope job's test passes 20 cases, among them an approval by the author's own team, a note missing an attempt's result, and a change that meets no criterion.
