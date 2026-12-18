# AI-1.7.1: AI-Specific Threat Taxonomy Adoption

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-11, on the demo clock |
| Story | [AI-1.7](https://github.com/jessestarkey/Kestrel/issues/715) |
| Issue | [#716](https://github.com/jessestarkey/Kestrel/issues/716) |
| Performed by | Ingrid Solberg, ML Team lead |
| Approved by | Configuration Control Board, [CCB-2027-135](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-11(2) (partial), SA-15(2) (partial) |

## What Was Done

KESTREL now has one AI threat taxonomy for every AI threat model. It groups the custom Threagile engine's 34 AI rules into thirteen classes, each tied to the MITRE ATLAS techniques and OWASP entries its rules cite. Nine classes reach every AI system, and four reach only agents.

The taxonomy also fixes the completed model standard. Every AI threat model must cover the training data, the query interface, any base model, and wrong output. An agent's model must also cover its tools, its memory, and the trust of each input source. AISP Section 4 states the standard word for word.

Each of the seven AI threat models, TM-005 to TM-011, has a profile against the standard. The profile records which classes were ruled out and why.

## Artifacts

| Artifact | Kind |
|---|---|
| [The taxonomy](https://github.com/jessestarkey/Kestrel/blob/main/threat-models/ai-taxonomy.yaml) | Real, in this repository |
| [The AI threat model profiles](https://github.com/jessestarkey/Kestrel/blob/main/threat-models/ai-profiles.yaml) | Real, in this repository |
| [AISP Section 4](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#4-ai-threat-modeling-and-abuse-scenarios) | Real, in this repository |
| [The engine rule reference](https://github.com/jessestarkey/Kestrel/blob/main/threat-models/docs/rule-reference.md) | Real, in this repository |

## How It Was Verified

- [The AI threat model check](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/check_ai.py) fails if an engine AI rule is in no class or in two, or if a class cites an ATLAS technique none of its rules cite. It also fails if AISP Section 4 drifts from the standard, or if a profile leaves an element unanswered. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/test_check_ai.py) breaks each rule once.
- The existing gate, library, and staleness checks still pass, and no register entry of a non-AI application changed.
