# AP-2.18.1: Sensitive File/Path Change Detection Rules

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-14, on the demo clock |
| Story | [AP-2.18](https://github.com/jessestarkey/Kestrel/issues/569) |
| Issue | [#570](https://github.com/jessestarkey/Kestrel/issues/570) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board |
| Controls supported | CM-3(1) (partial) |

## What Was Done

The [sensitive path list](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/CODEOWNERS) names 36 paths whose change alters what the pipeline enforces. They cover pipeline definitions and templates, infrastructure as code, admission and pipeline policy, and security configuration such as keys, identities, and the hubs' rule base. They also cover every Artifactory ecosystem's dependency manifests, and the instruction and tool files AI coding agents read, such as CLAUDE.md, AGENTS.md, and .mcp.json.

GitLab code owners match every merge request against the list and flag a change that touches one, before it can merge. The list sits under .gitlab/, which is itself a sensitive path, so removing a path is a sensitive change too.

## Artifacts

| Artifact | Kind |
|---|---|
| [The sensitive path list](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/CODEOWNERS), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/check.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/test_check.py) | Real, in this repository |
| [Decision CCB-2027-040](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| A flagged merge request in GitLab | Notional, would exist in a live system |

## How It Was Verified

- The check confirms both sections are required and list the same paths, and that the paths cover every category the SIP names and every Artifactory ecosystem's manifests. It also confirms every file in this repository that sets what the pipeline enforces matches a path, including the list itself. A test proves it rejects nine broken settings, such as the Security Team section made optional.
