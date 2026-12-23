# ID-3.3.5: Tool-Provider Catalog Drift Detection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-3.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with Mission Team 2 |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-9 (partial) |

## What Was Done

Each provider's approval now records its catalog's SHA-256 hash. The planning tool gateway rebuilds the catalog and compares the hash each time it connects. A difference, an expired approval, or a withdrawn one holds every call with the safe default until the catalog is re-reviewed.

The same comparison runs in the repository check, so a change to the action contracts or the coding agent's policy fails until its hash and approval are recorded again. A Splunk detection raises every refused call that cites a held provider. Approvals expire within a year.

## Artifacts

| Artifact | Kind |
|---|---|
| [The agent register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/agents.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_agents.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_agents.py), providers section | Real, in this repository |
| [The catalog tool](https://github.com/jessestarkey/Kestrel/blob/main/infra/agent-tools/catalog.py) and [the planning tool gateway](https://github.com/jessestarkey/Kestrel/blob/main/infra/agent-tools/gateway.py) | Real, in this repository |
| [The agent identity detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/agent-identity.yaml) | Real, in this repository |

## How It Was Verified

- The gateway test holds every call on a changed catalog, an expired approval, and a provider no longer approved.
- The check rejects a catalog changed without re-review, an expired approval, and one that runs past a year.
