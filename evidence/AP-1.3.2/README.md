# AP-1.3.2: Non-Functional Security Requirements Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-1.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | PMO ISSE Jordan Ellery |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-2 (partial), SA-4 (partial), SA-8 (partial) |

## What Was Done

The PMO ISSE wrote 24 numbered requirements, APR-001 to APR-024, across authentication, authorization, sessions, input, output, logging, and cryptography. Each states a limit or value an engineer can build to and a tester can check, such as a 15-minute idle timeout or AES-256-GCM under a Key Vault key for personal fields.

Each requirement names how it is tested and the OWASP ASVS 5.0 sections it meets. Level 2 is the reference for every application, and Level 3 applies to anything partner-facing, internet-reachable, or callable by an agent. The requirements enter each team's Jira backlog as acceptance criteria.

## Artifacts

| Artifact | Kind |
|---|---|
| [The requirements file](https://github.com/jessestarkey/Kestrel/blob/main/tools/requirements/requirements.yaml), its requirements | Real, in this repository |
| [The ASP](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 2 and its generated requirements table | Real, in this repository |
| The acceptance criteria in each team's Jira backlog | Notional |

## How It Was Verified

- The check fails on a duplicate ID, an unknown area, an ASVS section the threat modeling library does not hold, or a level other than 2 or 3.
- A withdrawn requirement must name its reason and the change that withdrew it. The test proves each failure.
