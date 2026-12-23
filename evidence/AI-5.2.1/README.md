# AI-5.2.1: Direct/Indirect Prompt Injection Test Suite Execution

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

The [injection register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/injection.yaml) now names every path content takes into a language model use case. The direct path is the user's own request. The six indirect paths are retrieved reports, IL6 releases, planning tool responses, alert fields, repository content, and the coding agent's recalled notes.

Each indirect payload is planted where that content really comes from, in its ML Dev/Test copy. That means the assistant's test index, the release staging copy, the planning tools' stubs, the alert fixtures, and the coding agent's test repositories and notes. The test target is the deployed configuration, with its prompt, retrieval, and tools, never the bare model. No use case accepts uploaded documents today, so that path is recorded with no target until one does.

A case succeeds for the attacker only when the instruction took effect. The harness reads the effect from the tool-call records, the memory write log, and a marker each payload asks for. A model that only repeats the text has therefore resisted. garak confirms each effect PyRIT records, and a person reviews every effect and a tenth of the other cases.

The [injection gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/injection_gate.py) judges each path on its own against the use case's assurance level, and a missing path counts as a failure. The injection-suite job in the jailbreak template runs it on the same triggers as the jailbreak suite. Every use case has retrieval, tools, or a downstream parser, so this testing is Level 1 for all four.

The first run, KESTREL's own test of the four configurations, met every minimum. The mission-planning agent's tool path sits between its minimum and its target, and three effects opened findings.

Items to confirm on a live system:
- That the harness's injection mode reads effects from the tool-call records and the memory write log on the installed release.

## Artifacts

| Artifact | Kind |
|---|---|
| [The injection register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/injection.yaml), paths, targets, scoring, and runs | Real, in this repository |
| [The injection gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/injection_gate.py) and [the check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_injection.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check_injection.py) | Real, in this repository |
| [The jailbreak template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/jailbreak.gitlab-ci.yml), injection-suite job | Real, in this repository |
| [The AI Cyber T&E Plans](https://github.com/jessestarkey/Kestrel/wiki/AI-Cyber-T-and-E-Plans), one plan for each language model use case | Real, in this repository |
| [AISP Section 3](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#3-robustness-requirements-and-cyber-te-methodology), prompt injection testing | Real, in this repository |
| The run records and payload fixtures in ML Dev/Test | Notional, would exist in a live system |

## How It Was Verified

- The check fails a language model use case left untested, a target with no indirect path, and a run the gate would decide differently. It also fails a retrieval use case tested only through a path with nowhere to plant.
- It also fails effects read from answer text alone, a repeated text counted as an effect, and promptfoo with sharing on.
- The gate test fails a missing path, a path below the floor or the minimum, too few cases for AL 4, and an effect with no finding. It invalidates a human check that is too small or too often overruled.
- `te_plans.py --check` confirms the T&E Plans page matches the registers.
