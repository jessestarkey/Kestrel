# AI-1.7.3: AI Threat-Model-Finding-to-Backlog Conversion

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-11, on the demo clock |
| Story | [AI-1.7](https://github.com/jessestarkey/Kestrel/issues/715) |
| Issue | [#718](https://github.com/jessestarkey/Kestrel/issues/718) |
| Performed by | Ingrid Solberg, ML Team lead |
| Approved by | Jordan Ellery, PMO ISSE |
| Controls supported | SA-11(2) (partial), SA-15(2) (partial) |

## What Was Done

Each AI finding in the threat model backlog now names the team that closes it. The taxonomy gives each class a route: data engineering, the serving interface owner, or the selection decision. Classes that need a robustness requirement also route to Robustness Requirements Definition (`AI-1.6`).

Coverage gaps become backlog items too. The TM-007 gap is now an item under PLAT-1327, so it is tracked to its due date like any other finding.

## Artifacts

| Artifact | Kind |
|---|---|
| [The backlog generator](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/backlog.py) | Real, in this repository |
| [The threat model backlog](https://github.com/jessestarkey/Kestrel/blob/main/threat-models/backlog.json) | Real, in this repository |
| The Jira items each backlog entry becomes | Notional, would exist in a live system |

## How It Was Verified

- The AI threat model check fails if an AI finding or coverage gap lacks the routes its classes give, or if a coverage gap is not a backlog item.
- [The backlog test](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/test_backlog.py) still passes.
