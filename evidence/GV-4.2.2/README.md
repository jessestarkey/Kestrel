# GV-4.2.2: MITRE ATLAS Program-Level Threat Ranking

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-11-06, on the demo clock |
| Story | [GV-4.2](https://github.com/jessestarkey/Kestrel/issues/1424) |
| Issue | [#1426](https://github.com/jessestarkey/Kestrel/issues/1426) |
| Performed by | Jordan Ellery, PMO ISSE, with the ML Team and the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-148](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-3 (partial) |

## What Was Done

The PMO ISSE ranked the thirteen attack classes of the AI threat taxonomy across the whole estate. Each class was rated by likelihood and impact on a five-point scale, not by finding count. The evidence for each class comes from the threat model gate snapshots and the program risk register.

Prompt injection and supply chain compromise rank High. Tool misuse, the consequence of a wrong output, poisoning, evasion, disclosure, extraction, privilege compromise, inference, and memory poisoning rank Moderate. Operations is Low, and rogue or cascading agents are Very Low.

One weakness matters only across the estate. Three use cases share one foundation model deployment, but each tests prompt injection only against its own prompt. It is entered in the program risk register as RISK-2028-010, with POA&M item POAM-2028-006 for a shared injection suite.

## Artifacts

| Artifact | Kind |
|---|---|
| [The assessment and ranking](https://github.com/jessestarkey/Kestrel/blob/main/threat-models/ai-assessment.yaml) | Real, in this repository |
| [RISK-2028-010 in the risk register](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/register.yaml) | Real, in this repository |
| [POAM-2028-006](https://github.com/jessestarkey/Kestrel/blob/main/tools/poam/poam.yaml) | Real, in this repository |

## How It Was Verified

- [The assessment check](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/ai_assessment.py) fails when a taxonomy class is missing or ranked twice, or when a rating differs from its score band. It also fails when the order is wrong, or when the ranking is more than a year old. It also fails when an estate weakness has no risk entry on the assessment route. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/test_ai_assessment.py) breaks each rule.
- [The risk register check](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/check_register.py) and [the POA&M check](https://github.com/jessestarkey/Kestrel/blob/main/tools/poam/check.py) pass with the new entries.
