# AI-8.10.4: System Prompt Pre-Deployment Testing and Periodic Audit

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [AI-8.10](https://github.com/jessestarkey/Kestrel/issues/907) |
| Issue | [#911](https://github.com/jessestarkey/Kestrel/issues/911) |
| Performed by | Priya Raman, ISSO |
| Approved by | [CCB-2027-165](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-3 (partial) |

## What Was Done

Each prompt version now records its pre-deployment tests: function, output policy, and, for a first version or one that changes roles or limits, the jailbreak and injection suites from the robustness register. The four existing prompts carry backfilled tests.

The inventory also holds a yearly audit of every prompt. A new foundation model version or deployment, a change to the acceptable use policy, or a new use case on a foundation model also triggers one. The audit covers version control, review status, hardening, test currency, and alignment with the acceptable use policy, and reports to the ISSO and the AI/ML Governance Review Board.

The first audit is due by 18 October 2029, a year after the first prompts were approved. Each audit recorded later must cover every prompt in the inventory.

## Artifacts

| Artifact | Kind |
|---|---|
| [The system prompt inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/prompts/register.yaml) | Real, in this repository |
| [AISP Section 2, prompt review and audit](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#2-model-selection-component-vetting-and-third-party-api-governance) | Real, in this repository |

## How It Was Verified

- [The prompt check](https://github.com/jessestarkey/Kestrel/blob/main/infra/prompts/check.py) fails a version without passing function and output policy tests, and a material change without the adversarial suites. It also fails when the audit is overdue, when an audit misses a prompt, or when audits fall more than a year apart. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/prompts/test_check.py) breaks each rule.
