# AP-1.4.3: Risk-Based Threat Modeling Scoping and Triage

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-23, on the demo clock |
| Story | [AP-1.4](https://github.com/jessestarkey/Kestrel/issues/494) |
| Issue | [#497](https://github.com/jessestarkey/Kestrel/issues/497) |
| Performed by | PMO ISSE |
| Approved by | Configuration Control Board |
| Controls supported | SA-15 (partial) |

## What Was Done

Each intake request's answers now set the rigor its threat model requires. Anything partner-facing, internet-reachable, able to act on aircraft, or callable by an agent gets the full model. Anything else models only its data flows and trust boundaries.

The threat model register lists every intake request with its required rigor and its model, or the date its model is due. GitLab, Onboard detection, the mission-planning agent, and Confluence require the full model. GitLab, Artifactory, and Dependency-Track are due 2028-03-31, and the seven AI use cases are due 2028-07-31, before any corpus is assembled.

## Artifacts

| Artifact | Kind |
|---|---|
| [The intake form's rigor rule](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/intake.yaml) and [its logic](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/intake.py) | Real, in this repository |
| [The threat model register](https://github.com/jessestarkey/Kestrel/blob/main/threat-models/register.yaml) | Real, in this repository |
| [ASP, Section 2](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#2-security-requirements-and-threat-modeling), version 1.5 | Real, in this repository |
| [Decision CCB-2027-064](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |

## How It Was Verified

- The intake check confirms the rigor rule names options the form offers and matches ASP Section 2's own sentence. Its test proves a rule that leaves out agents, or names an option the form lacks, is rejected.
- The gate check confirms every intake record has one register entry, and no more and that each entry's rigor is the one its answers require. It fails when a pending model passes its due date.
