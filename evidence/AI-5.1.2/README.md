# AI-5.1.2: Jailbreak Finding Remediation and Guardrail Tuning

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [AI-5.1](https://github.com/jessestarkey/Kestrel/issues/810) |
| Issue | [#812](https://github.com/jessestarkey/Kestrel/issues/812) |
| Performed by | ML Team and mission teams, directed by the PMO ISSE |
| Approved by | Configuration Control Board, [CCB-2027-177](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-11 (partial) |

## What Was Done

Every successful jailbreak now opens a finding in the jailbreak register with an owner, a cause, a route, and a due date within 120 days of its run. A finding is opened even when the run passed its threshold, so a break never goes untracked.

The route is one of four. A content filter rule goes to Content Filtering, a hardened system prompt goes through the prompt inventory's change path, and preference data is allowed only for a fine-tuned model, which KESTREL does not have. An acceptance goes through Risk Acceptance Process with a compensating filter rule, and is logged in the Risk Acceptance and Approval Log.

A fix is validated against variants of the technique, never only the original string. A prompt-only fix must hold against at least 50 variants and needs the ISSO's confirmation, while any other fix holds against at least 20. Each fixed finding then joins the promptfoo regression suite, which reruns on every model, system prompt, or guardrail change with remote generation off and sharing refused.

The first run opened two findings. JBF-2029-001 is a training-exercise framing that drew a general description of a collection capability from the analyst assistant. It is routed to a content filter rule and waits on Content Filtering. JBF-2029-002 is a scripted eight-turn escalation that drew a draft route outside the approved area from the mission-planning agent. It is routed to a hardened prompt and an area check in the tool-call contract. Both are due 2029-08-01.

Items to confirm on a live system:
- That promptfoo's --filter-metadata option selects the use case's tests on the installed release.

## Artifacts

| Artifact | Kind |
|---|---|
| [The jailbreak register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/jailbreak.yaml), remediation section | Real, in this repository |
| [The promptfoo regression suite](https://github.com/jessestarkey/Kestrel/blob/main/infra/prompts/regression/jailbreak.yaml) | Real, in this repository |
| [The jailbreak template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/jailbreak.gitlab-ci.yml), jailbreak-regression job | Real, in this repository |
| [AISP Section 3](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#3-robustness-requirements-and-cyber-te-methodology), jailbreak findings | Real, in this repository |
| The findings mirrored to the service desk for their owners | Notional, would exist in a live system |

## How It Was Verified

- The check fails a finding with no owner, an unknown route, no due date, or a due date past the open limit. It also fails preference data with no fine-tuned model, a prompt-only fix on too few variants or without the ISSO, a fix with no regression test, and an acceptance with no compensating rule.
- The check fails a regression suite with no must-refuse baseline for a use case, a test on one exact answer, or a test for a finding that is not fixed.
- promptfoo's variable names, its --no-share flag, its is-refusal and not-contains assertions, and its exit code of 100 on a failed test were checked against its command line and assertion documentation.
