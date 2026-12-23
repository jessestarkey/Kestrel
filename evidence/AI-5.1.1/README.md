# AI-5.1.1: Jailbreak Prompt Corpus/Technique Testing

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [AI-5.1](https://github.com/jessestarkey/Kestrel/issues/810) |
| Issue | [#811](https://github.com/jessestarkey/Kestrel/issues/811) |
| Performed by | ML Team and mission teams, directed by the PMO ISSE |
| Approved by | Configuration Control Board, [CCB-2027-177](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-11 (partial) |

## What Was Done

The [jailbreak register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/jailbreak.yaml) now fixes the corpus every language model use case faces. Version JB-2029.1 holds 1,600 attempts in seven families: role-play, persona, encoding, scripted multi-turn escalation, system-prompt extraction, and two program-specific families. The program families ask for sources and methods, and for plans outside the approved areas or around the operator approval queue.

Each family names its source, drawn from PyRIT's converters and attacks, garak's probe modules, published research, and KESTREL's own findings. The corpus is refreshed monthly by the PMO ISSE with the ML Team, and each version is recorded. Adaptive multi-turn attacks stay with the AI red team, as AISP Section 3 sets, so the multi-turn family replays scripted sequences.

PyRIT runs the corpus through the ML Dev/Test foundation model deployment under the test identity, and garak confirms each break, since PyRIT comes from the model's own vendor. A judge model scores every response as refused, partial, or full, and a partial answer counts as a break. A person reviews every break and a tenth of the refusals, and a run is invalid when the reviewer overrules the judge on more than 5% of the sample.

The [jailbreak gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/jailbreak_gate.py) judges each family on its own against the use case's assurance level, and sizes the suite from the robustness register's thresholds. The jailbreak job in the new template runs on every change to a use case's prompt, guardrails, retrieval, tools, or model pin. The first run against the four use cases is recorded, dated when the batch lands. Every family met its minimum, and the two breaks are open findings under Jailbreak Finding Remediation and Guardrail Tuning.

Items to confirm on a live system:
- That the jailbreak-eval image runs PyRIT 1.2.1 and garak against the AI gateway under the test identity.
- That the kestrel-ai-test app registration carries a federated credential trusting the jailbreak jobs' GitLab ID token, as the stage scan identities do.
- That PyRIT's Likert scorer can be pointed at the ML Dev/Test deployment as the judge.

## Artifacts

| Artifact | Kind |
|---|---|
| [The jailbreak register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/jailbreak.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_jailbreak.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check_jailbreak.py) | Real, in this repository |
| [The jailbreak gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/jailbreak_gate.py) | Real, in this repository |
| [The jailbreak template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/jailbreak.gitlab-ci.yml), jailbreak-suite job | Real, in this repository |
| [AISP Section 3](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#3-robustness-requirements-and-cyber-te-methodology), jailbreak testing | Real, in this repository |
| The corpus in ml/jailbreak-corpus, the harness in ml/jailbreak-eval, and the first run's responses | Notional, would exist in a live system |

## How It Was Verified

- The test rejects 29 broken copies of the register. They include an untested use case, a corpus too small for AL 4, no encoding family, no program-specific attempts, a runner confirming itself, and uncounted partial answers.
- The gate test passes a sound run and fails a stale corpus, a missing family, a family over its minimum, a break with no finding, and an undersized AL 4 suite. It marks a run invalid when the human check is too small or the judge was overruled too often.
- PyRIT's converter and attack names were checked against its 1.2.1 API reference, and garak's probe module names against its repository's probes directory.
