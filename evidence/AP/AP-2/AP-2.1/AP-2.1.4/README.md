# AP-2.1.4: AI Coding Agent Guardrails

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [AP-2.1](https://github.com/jessestarkey/Kestrel/issues/504) |
| Issue | [#1079](https://github.com/jessestarkey/Kestrel/issues/1079) |
| Performed by | Owen Pritchard, Tier 0 administrator, with Kendra Voss, ISSO |
| Approved by | [CCB-2027-165](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

The coding agent's sandbox action policy is written in Rego and denies by default. A command, path, or action runs only when its allowlists name it. It refuses force pushes, pushes to protected branches, hard resets, amended commits, and other history rewrites. It also refuses network tools, command substitution, paths outside the workspace, and credential stores. Pipeline, ownership, and security files change only when the developer asked, and the agent never writes its own instruction files. A sub-agent never holds a permission its parent lacks.

KESTREL's security analyzer asks the policy about every action and refuses it when the policy denies it or cannot be reached. The OpenHands configuration turns off browsing, Jupyter, and automatic repository instructions, keeps conversations in memory, and gives the sandbox no host network. Repository instructions and setup scripts load only by the digest the developer approved.

## Artifacts

| Artifact | Kind |
|---|---|
| [The coding agent configuration](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/config.toml) | Real, in this repository |
| [ASP Section 3, Coding agent guardrails and credentials](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#3-secure-coding-and-dependency-standards) | Real, in this repository |
| [The sandbox action policy and its tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/coding-agent/) | Real, in this repository |
| [The security analyzer](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/analyzer.py) | Real, in this repository |

## How It Was Verified

- `opa test infra/policy/coding-agent` passes ten tests that cover each refusal and the ordinary work the agent must still do.
- [The coding agent check](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/check.py) holds the configuration, the policy data, and the analyzer to the design, including failing closed. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/test_check.py) refuses 18 broken copies.
