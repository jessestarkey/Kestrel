# AI-8.10.1: System Prompt Inventory and Version Control

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-11-06, on the demo clock |
| Story | [AI-8.10](https://github.com/jessestarkey/Kestrel/issues/907) |
| Issue | [#908](https://github.com/jessestarkey/Kestrel/issues/908) |
| Performed by | Priya Raman, ISSO, with each owning team |
| Approved by | Configuration Control Board, [CCB-2027-148](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-2(2) (partial) |

## What Was Done

Priya Raman asked each team owning a use case on the foundation model which system prompts it runs. The Security Team, both mission teams, and the Platform Team answered, and four prompts were found, one per use case. None was fielded outside the pipeline.

Each prompt is an entry in the system prompt inventory, which extends its use case's record. The entry names the model, the sending service, the owner, the author, the purpose, and a four-hour rollback time. The text sits under prompts/ in the use case's repository, which CODEOWNERS now holds.

The coding agent's framework carries its own system prompt, pinned with the framework's release. The inventory holds KESTREL's instructions ahead of it.

## Artifacts

| Artifact | Kind |
|---|---|
| [The system prompt inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/prompts/register.yaml) | Real, in this repository |
| [The four prompts](https://github.com/jessestarkey/Kestrel/blob/main/infra/prompts/) | Real, in this repository |
| [CODEOWNERS](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/CODEOWNERS) | Real, in this repository |
| [AISP Section 2, System prompts](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#2-model-selection-component-vetting-and-third-party-api-governance) | Real, in this repository |

## How It Was Verified

- [The prompt check](https://github.com/jessestarkey/Kestrel/blob/main/infra/prompts/check.py) fails when a use case on the foundation model has no prompt, or when an entry lacks its owner or rollback time. It also fails when a file that looks like a prompt sits outside the inventory. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/prompts/test_check.py) breaks each rule.
- [The SIA intake check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/check_sia.py) and [the GitLab check](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/check.py) pass with prompts/ as a controls path.
