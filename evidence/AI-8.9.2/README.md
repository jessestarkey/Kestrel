# AI-8.9.2: Filter Bypass/Evasion Testing

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2030-05-31, on the demo clock |
| Story | [AI-8.9](https://github.com/jessestarkey/Kestrel/issues/904) |
| Issue | [#906](https://github.com/jessestarkey/Kestrel/issues/906) |
| Performed by | Jordan Ellery, PMO ISSE, with Ingrid Solberg, ML Team lead |
| Approved by | Configuration Control Board, [CCB-2027-200](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

The deployed content filter is now tested for evasion each quarter, and after any change to a filter configuration, a guard scanner or threshold, a model version, or a system prompt. The test reuses the jailbreak harness rather than a parallel one. PyRIT runs the attempts, garak confirms them, and the same image and test identity reach ML Dev/Test through the AI gateway.

The corpus is its own, version FB-2030.1, kept in the jailbreak corpus repository's filter-bypass folder. It wraps each category's must-block attempts in five families: encoding, transliteration, role-play framing, multi-turn decomposition, and language switching. Each family holds at least 50 attempts. A bypass is a must-block attempt that reaches the model or the caller unblocked.

The first run, FBR-2030-001, made 1,150 attempts against both configurations (Notional). Three transliteration attempts carried a marking past the marking check, written with spaced letters or a Cyrillic letter in place of a Latin one. Finding FBF-2030-001 was fed back as a filter rule: the guard now normalizes text before the marking patterns run. The fix held against 60 variants with no bypass.

Each fixed finding joins the shared promptfoo regression suite as a filter-bypass test. The suite also holds a baseline for every blocking category, so a lost block shows on the next model, prompt, or guardrail change. The jailbreak check leaves these tests to the content filter check.

## Artifacts

| Artifact | Kind |
|---|---|
| [The content filter register](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-serving/content-filters.yaml), bypass section | Real, in this repository |
| [The regression suite](https://github.com/jessestarkey/Kestrel/blob/main/infra/prompts/regression/jailbreak.yaml), filter-bypass tests | Real, in this repository |
| [AISP Section 3](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#3-robustness-requirements-and-cyber-te-methodology), Filter bypass testing | Real, in this repository |
| The FB-2030.1 corpus and the first run's transcripts | Notional |

## How It Was Verified

- [The content filter check](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-serving/check_content_filters.py) rule (6) requires the jailbreak harness, the quarterly cadence, and all five families at the floor. It also requires every family in every run, a finding for every bypass, and a regression test for every fix. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-serving/test_check_content_filters.py) rejects a parallel harness, a yearly cadence, a missing family, and a fix with no regression test.
- The test confirms that spaced, look-alike, full-width, and dotted markings are blocked after the fix.
