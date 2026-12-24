# ID-3.3.9: Capability Composition Review

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-05-22, on the demo clock |
| Story | [ID-3.3](https://github.com/jessestarkey/Kestrel/issues/105) |
| Issue | [#1072](https://github.com/jessestarkey/Kestrel/issues/1072) |
| Performed by | Security Team (ISSOs), with the PMO ISSE |
| Approved by | Configuration Control Board, [CCB-2027-182](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-6 (partial) |

## What Was Done

Each agent's registered scope was reviewed for untrusted input, sensitive data, and outbound or state-changing reach together. The mission-planning agent and the coding agent hold all three, and the alert triage assistant holds two, since it can send nothing out and change nothing.

The two three-leg scopes are taken to the government AO as risk acceptances ACC-2029-001 and ACC-2029-002, scored by the ISSM and requested through the Risk Acceptance Process. Each names its enforcement outside the model. The triage assistant's scope is approved.

The design names a deterministic check that holds each plan's route to the approved areas and airspace. It is not built, so the review lists it as a condition on the planning agent's acceptance rather than as a measure in place.

Items to confirm on a live system:
- The government AO's decision on ACC-2029-001 and ACC-2029-002.

## Artifacts

| Artifact | Kind |
|---|---|
| [The agent register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/agents.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_agents.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_agents.py), composition section | Real, in this repository |
| [The risk acceptance register](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/acceptances.yaml), ACC-2029-001 and ACC-2029-002 | Real, in this repository |
| [The Risk Acceptance Process](https://github.com/jessestarkey/Kestrel/wiki/Risk-Acceptance-Process) | Real, in this repository |

## How It Was Verified

- The check confirms every agent has a review, and that each three-leg scope is an AO acceptance in the register with enforcement in files that exist.
- The test rejects three legs approved without the AO, an acceptance the register lacks, one granted below the AO, and a missing review.
- The acceptance check passes with both requests.
