# AP-1.4.2: Threat Modeling Tool Selection and Deployment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-23, on the demo clock |
| Story | [AP-1.4](https://github.com/jessestarkey/Kestrel/issues/494) |
| Issue | [#496](https://github.com/jessestarkey/Kestrel/issues/496) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | SA-15(2) (partial) |

## What Was Done

The threat model workflow runs every model on each change to the models, the methodology, or the intake records. It validates each model, merges its fragments, adds the program's risk rules, runs Threagile, gates the result, and keeps the report as a build artifact. The models are versioned YAML in the program repository, beside the architecture documentation they describe.

The workflow builds the custom Threagile image from the fork at the commit the threat model register pins, never from a moving branch, so every run is reproducible. In the real system the image comes through Artifactory's ghcr.io mirror after its signature is verified.

## Artifacts

| Artifact | Kind |
|---|---|
| [The threat model workflow](https://github.com/jessestarkey/Kestrel/blob/main/.github/workflows/threat-models.yml) | Real, in this repository |
| [The threat model register](https://github.com/jessestarkey/Kestrel/blob/main/threat-models/register.yaml), pinning the engine commit | Real, in this repository |
| The Threagile image pulled through Artifactory's ghcr.io mirror after signature verification | Notional, would exist in a live system |
| [ASP, Section 2](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#2-security-requirements-and-threat-modeling), version 1.5 | Real, in this repository |
| [Decision CCB-2027-064](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |

## How It Was Verified

- The gate check fails if the register's engine is not a full commit, or if the workflow builds any other commit. A test proves both are rejected.
- The image was built from the pinned remote commit, as the workflow does, and the Confluence model ran through it with every finding tracked.
