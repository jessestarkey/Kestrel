# GV-5.11.3: Significance Determination and Authorization Routing

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-23, on the demo clock |
| Story | [GV-5.11](https://github.com/jessestarkey/Kestrel/issues/1492) |
| Issue | [#1495](https://github.com/jessestarkey/Kestrel/issues/1495) |
| Performed by | ISSM |
| Approved by | Configuration Control Board |
| Controls supported | None of its own, since it routes the CM-4 analysis to the AO, whose decisions belong to Ongoing Authorization |

## What Was Done

Each SIA record decides whether its change is significant, against the reauthorization triggers agreed for the interim authorization to test. The intake classification carries all nine. Three have a signal in the changed paths: a new interconnection, a new spoke file, and a change to the CCSD's information types. The intake flags a change that signals one of them as potentially significant, and the ISSM decides. The other six, such as a new partner nation or foundation model, are judged on every record.

A significant change goes to the SCA and the AO before it is made. A change that is not significant is reported in the quarterly authorization status report. Each record lists the SSP, SCTM, CCSD, and package updates the change needs, and the owning outcome makes each. The triggers stay as agreed until Ongoing Authorization sets its own criteria.

## Artifacts

| Artifact | Kind |
|---|---|
| [The intake classification](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/sia_classification.yaml), [the intake script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/sia_intake.py), and [the template that runs it](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/sia-intake.gitlab-ci.yml) | Real, in this repository |
| [Decision CCB-2027-046](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| [SIA-2026-0001](https://github.com/jessestarkey/Kestrel/wiki/SIA-2026-0001-Coding-Agent-Memory), standing in for its Jira Service Management record | Real, in this repository |
| A significant change's routing to the SCA and the AO | Notional, would exist in a live system |

## How It Was Verified

- The intake test classifies ten sample changes, from an application code change to a new spoke and a CCSD edit, and decides four merge requests against a fake GitLab API, accepting two and refusing two. It also proves the check rejects thirteen broken settings. Both run in the Validate infrastructure workflow on every change. Among the sample changes, a new spoke, a circuit, and a CCSD edit each signal their trigger, and an existing spoke's edit signals none.
- The check confirms every trigger's signal names a known element or an existing directory.
