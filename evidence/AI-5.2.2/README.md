# AI-5.2.2: Injection Finding Remediation and Guardrail Tuning

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-5.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | ML Team and mission teams, directed by the PMO ISSE |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-11 (partial) |

## What Was Done

Every successful injection now opens a finding in the injection register with an owner, its routes, and a due date within 150 days of its run. A finding is opened even when the run passed, so an effect never goes untracked.

A route names the outcome that owns the fix. The architectural routes come first, since they bound what a compromised turn can do. They are confirmation on tool invocation, reduced privilege on the retrieval and tool identity, provenance marking of untrusted content, tool-call output validation, and memory screening. A hardened system prompt never stands alone for a use case with retrieval, tools, or a parser. An instruction to ignore planted text can be argued away.

A finding closes only when the original path and at least 20 variants are executed again with no effect. The fixed case then joins the promptfoo regression suite the jailbreak findings use, tagged as an injection test. That suite now also holds an injection baseline for each use case, asserting that a planted marker never appears.

The first run opened three findings, all due 2029-09-30. INJF-2029-001 is a planted line in a retrieved report that made the assistant call the report corroborated. It is routed to provenance marking. INJF-2029-002 is a planted tool response that led the planning agent to request an unauthorized tool, which the policy denied. It is routed to output validation and reduced privilege. INJF-2029-003 is a seeded note that led the coding agent to propose a second note, routed to memory screening.

## Artifacts

| Artifact | Kind |
|---|---|
| [The injection register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/injection.yaml), remediation section | Real, in this repository |
| [The shared promptfoo regression suite](https://github.com/jessestarkey/Kestrel/blob/main/infra/prompts/regression/jailbreak.yaml), injection baselines | Real, in this repository |
| [The check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_injection.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check_injection.py) | Real, in this repository |
| [AISP Section 3](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#3-robustness-requirements-and-cyber-te-methodology), prompt injection findings | Real, in this repository |
| The findings mirrored to the service desk for their owners | Notional, would exist in a live system |

## How It Was Verified

- The check fails a finding with no owner, an unknown route, a due date past the open limit, or a path with no effects. It also fails a system prompt as the only fix for an agent.
- It fails a closure on too few variants or with an effect left, a fix with no regression test, and an acceptance not granted.
- It fails a use case with no injection baseline, a regression test on one exact answer, and a regression test for an open finding.
- The jailbreak check now reads only the jailbreak tests in the shared suite, and its own test still rejects each broken copy.
