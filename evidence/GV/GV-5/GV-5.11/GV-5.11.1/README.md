# GV-5.11.1: SIA Intake and Change Classification

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-23, on the demo clock |
| Story | [GV-5.11](https://github.com/jessestarkey/Kestrel/issues/1492) |
| Issue | [#1493](https://github.com/jessestarkey/Kestrel/issues/1493) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board |
| Controls supported | CM-4 (partial) |

## What Was Done

Every change process feeds one intake, the Security Impact Analysis request type in Jira Service Management. Six processes are named in the intake classification: asset changes made as code, application releases, model and prompt changes, retraining, maintenance including the fleet's, and emergency changes. A job on every merge request reads the paths the request changes and classifies the change by the authorization elements those paths touch. The elements are the boundary, interconnections, information types, categorization, privacy, and control implementations, and the last is the CODEOWNERS sensitive path list itself.

The board approved two standing classes in CCB-2027-046. A merge request that touches no element is a standard application release, and the job alone classifies it. Retraining within a model's approved envelope is the other, classified by the continuous training pipeline once it is built. Any other merge request fails the job until its description cites an SIA record, so no change outside a standing class merges unanalyzed. Section 2 of CMP draft 0.14 records the intake.

## Artifacts

| Artifact | Kind |
|---|---|
| [The intake classification](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/sia_classification.yaml), [the intake script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/sia_intake.py), and [the template that runs it](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/sia-intake.gitlab-ci.yml) | Real, in this repository |
| [The intake check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/check_sia.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_sia_intake.py) | Real, in this repository |
| [CMP draft 0.14](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#2-change-management), Section 2 | Real, in this repository |
| [Decision CCB-2027-046](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| A merge request refused for want of an SIA record, and its sia-intake.json | Notional, would exist in a live system |

## How It Was Verified

- The intake test classifies ten sample changes, from an application code change to a new spoke and a CCSD edit, and decides four merge requests against a fake GitLab API, accepting two and refusing two. It also proves the check rejects thirteen broken settings. Both run in the Validate infrastructure workflow on every change.
- The check confirms the controls element is the same list as CODEOWNERS, that every infrastructure path the classification names exists, and that every change process feeds the intake. Run against commit b615444, the pipeline integrity guard, the classifier found control implementations touched and required a record.
- The merge request diffs and merge request APIs the script reads were confirmed in GitLab's documentation for AP-2.23.2. The intake has not yet run against the live GitLab instance.
