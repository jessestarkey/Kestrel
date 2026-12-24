# AI-8.15.1: Agent Memory Scope and Retention Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-8.15](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Owen Pritchard, Platform Team lead, with Mission Team 2 for the mission-planning agent |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-3 (partial), SI-12 (partial) |

## What Was Done

The memory register now records what memory each of the three agents keeps. The mission-planning agent keeps working memory for one session only, since its drafts reach a station, and the triage assistant keeps none. The coding agent alone may keep persistent memory, under review board decision AIRB-2027-004.

The coding agent's memory has two scopes. A repository note is keyed to the session's repository, and a user note to the session's developer. The memory module takes each key from the session, never from the request, so a recall cannot reach another repository's or developer's notes. The memory policy also refuses a write that names any other repository or developer.

Each note expires 180 days after a developer last confirmed it. Confirmation keeps the original write time and reseals the entry. A nightly purge deletes expired notes, since Azure AI Search keeps a document until it is deleted, and archiving a repository or removing an account deletes that scope's notes.

The notes live in the agent-memory index in Platform Prod, under a new customer-managed key. The index joins the managed service, private endpoint, service firewall, logging, data service, and platform baseline registers, and the threat model library traces it. Memory stays turned off until the review board closes its condition and the injection classifier passes the component catalog.

## Artifacts

| Artifact | Kind |
|---|---|
| [The memory register](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/memory.yaml) | Real, in this repository |
| [The memory module](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/memory.py) | Real, in this repository |
| [The memory policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/coding-agent/memory.rego) and [its data](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/coding-agent/data.json) | Real, in this repository |
| [The index definition](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/memory-index.json) and [the CMK register entry](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/cmk-register.yaml) | Real, in this repository |
| [AISP Section 9](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#9-agent-memory-scopes-and-retention) | Real, in this repository |
| The agent-memory search service in Platform Prod | Notional, would exist in a live system |

## How It Was Verified

- [The memory module's test](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/test_memory.py) shows another repository and another developer recall nothing of a note's scope. It also shows expiry after 180 days, renewal by confirmation, and deletion on archive.
- [The memory policy's tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/coding-agent/memory_test.rego) refuse a write naming another repository or developer, an unknown scope, and a session with no repository.
- [The memory check](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/check_memory.py) holds the register to the agent register, the policy data, the index, the key register, and the AISP. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/test_check_memory.py) refuses 16 broken copies, including memory turned on with the board condition open.
