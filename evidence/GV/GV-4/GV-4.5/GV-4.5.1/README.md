# GV-4.5.1: Regulatory/Framework Requirement Mapping and Gap Analysis

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-11, on the demo clock |
| Story | [GV-4.5](https://github.com/jessestarkey/Kestrel/issues/1437) |
| Issue | [#1438](https://github.com/jessestarkey/Kestrel/issues/1438) |
| Performed by | Jordan Ellery, PMO ISSE |
| Approved by | Configuration Control Board, [CCB-2027-135](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None |

## What Was Done

The PMO ISSE broke four AI instruments into 26 testable requirements and mapped each to the SADD outcomes that satisfy it. Two instruments bind KESTREL, the DoD AI Cybersecurity Risk Management Tailoring Guide and the DoD AI ethical principles. Two are voluntary, the NIST AI RMF and OWASP's agentic guidance.

Three requirements have no technical control to map to: documented human oversight, disparate performance across groups of people, and disclosure to people an automated decision affects. Each is an owned gap with KESTREL's position. Each sits on a voluntary instrument, so it is a recorded choice and not a POA&M finding.

The rows are the AI slice of Regulatory Compliance Mapping's register (`CO-1.1`), which takes them in when it is built. The mapping records the requirements each of the seven use cases is in scope of.

## Artifacts

| Artifact | Kind |
|---|---|
| [The AI regulatory mapping](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/regulatory.yaml) | Real, in this repository |
| [The AI Regulatory Mapping page](https://github.com/jessestarkey/Kestrel/wiki/AI-Regulatory-Mapping) | Real, in this repository |
| [AI/ML Governance Charter Section 5](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Governance-Charter#5-aiml-regulatory-and-framework-mapping) | Real, in this repository |

## How It Was Verified

- [The regulatory mapping check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_regulatory.py) fails if an instrument lacks its basis, if a requirement names neither outcomes nor a gap, or if it names an outcome the SADD does not hold. It also fails if an unmet binding requirement names no POA&M item, or if a gap's owner is not re-recorded within a year. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check_regulatory.py) breaks each rule once.
- No outside delivery was needed, since the instruments are public guidance.
