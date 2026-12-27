# GV-5.11.2: Security and Privacy Impact Determination and SIA Record

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-23, on the demo clock |
| Story | [GV-5.11](https://github.com/jessestarkey/Kestrel/issues/1492) |
| Issue | [#1494](https://github.com/jessestarkey/Kestrel/issues/1494) |
| Performed by | ISSM |
| Approved by | Configuration Control Board |
| Controls supported | CM-4 (partial) |

## What Was Done

Each change outside a standing class gets an SIA record, completed by the ISSM as analyst. The record determines the change's impact on each authorization element the intake classified, namely the boundary, interconnections, information types, categorization, control implementations, and privacy. It gives the rationale for each determination and names the controls to verify afterward. A change touching identity data, or any other personal information, is referred to the privacy officer to screen whether the PIA needs reassessment.

The record follows the SABER's SIA record template, and SIA-2026-0001, for the coding agent's persistent memory, is the first. The intake's classification arrives with the record, so the analyst starts from the elements the change's paths touch. Records are kept with their change records in Jira Service Management for the life of the system.

## Artifacts

| Artifact | Kind |
|---|---|
| [SIA-2026-0001](https://github.com/jessestarkey/Kestrel/wiki/SIA-2026-0001-Coding-Agent-Memory), standing in for its Jira Service Management record | Real, in this repository |
| [The intake classification](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/sia_classification.yaml), [the intake script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/sia_intake.py), and [the template that runs it](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/sia-intake.gitlab-ci.yml) | Real, in this repository |
| [Decision CCB-2027-046](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| Each SIA record in Jira Service Management | Notional, would exist in a live system |

## How It Was Verified

- The intake test classifies ten sample changes, from an application code change to a new spoke and a CCSD edit, and decides four merge requests against a fake GitLab API, accepting two and refusing two. It also proves the check rejects thirteen broken settings. Both run in the Validate infrastructure workflow on every change.
- The check confirms the record ID pattern the intake looks for matches the records already filed, so a cited record is one the SCA and AO can request.
- The ISSM reviewed SIA-2026-0001 against the template's sections and found each determination carries its rationale.
