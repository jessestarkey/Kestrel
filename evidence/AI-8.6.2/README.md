# AI-8.6.2: Sensitive-Data Leakage Output Scanning

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-8.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Ingrid Solberg, ML Team lead, with Priya Raman, ISSO |
| Approved by | [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-15 (partial) |

## What Was Done

The output guard scans every generative response for six leakage families before release. It runs LLM Guard's Regex, Ban Substrings, and Sensitive scanners as a library inside a KESTREL service, under the output register.

A credential, a classification marking above CUI, an echo of the use case's system prompt, or a verbatim report span over its principal's limit withholds the response. The marking patterns are written so control IDs and the plain word do not match.

An internal hostname or personal details are redacted instead, with a tag naming the family. Personal details use the same Presidio entities the release settings set for released datasets. The coding agent may name internal hosts, since its work is the infrastructure code.

The gateway traces only the verdict and the families that fired, never the response text.

Items to confirm on a live system:
- That the guard's system prompt fingerprints and corpus shingle index are rebuilt on each prompt release and each corpus change.
- That the Sensitive scanner's entity threshold matches the release settings at production load.

## Artifacts

| Artifact | Kind |
|---|---|
| [The output register](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-serving/outputs.yaml), leakage families and principal limits | Real, in this repository |
| [The output guard logic](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-serving/output_guard.py), decide | Real, in this repository |
| [The output check](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-serving/check_outputs.py) | Real, in this repository |
| [AISP Section 7](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#7-deployment-risk-and-optimization-governance), output validation | Real, in this repository |
| The output guard service with LLM Guard installed | Notional |

## How It Was Verified

- The test withholds a credential, a marking above CUI, a system prompt echo, and a long verbatim corpus run, and releases a short one.
- The test redacts an internal host for the analyst assistant, releases it for the coding agent, and redacts personal details the scanner finds.
- The test confirms a control ID and the plain word do not read as a marking.
- LLM Guard's output scanner list and the Regex, Ban Substrings, and Sensitive options were checked against its documentation.
