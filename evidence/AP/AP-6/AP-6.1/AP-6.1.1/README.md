# AP-6.1.1: ASP Development and Authoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-06, on the demo clock |
| Story | [AP-6.1](https://github.com/jessestarkey/Kestrel/issues/685) |
| Issue | [#686](https://github.com/jessestarkey/Kestrel/issues/686) |
| Performed by | PMO ISSE, with the Platform Team for the pipeline sections |
| Approved by | Configuration Control Board, chaired by the chief engineer |
| Controls supported | None, since the outcome's SA-15 claim rests on ASP Periodic Review and Revision |

## What Was Done

The Application Security Plan consolidates the Application focus area's determinations into one governing document. It covers application intake, the standing security requirements and threat modeling, the coding, license, and provenance standards, and adversarial code review. It also covers the release risk model, registry retention, runtime protection, and vulnerability disclosure.

It names the products the Security Implementation Plan selects, such as Threagile, Artifactory, Xray, and Contrast Protect, so its procedures can be followed as written. Sections that start in a later phase say so, and version 1.0 is the text the Configuration Control Board approved.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Application Security Plan, version 1.0](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan) | Real, in this repository |
| [Its source in the repository](https://github.com/jessestarkey/Kestrel/blob/main/tools/github/wiki/Application-Security-Plan.md), with its version history | Real, in this repository |

## How It Was Verified

- Every Application activity whose output belongs in the ASP traces to a section of it, and the SSP's plan pointers resolve to those sections.
- The Security Team checked each rule against what KESTREL has built since the first draft, including the package sources and the KMP's TLS and algorithm baselines.
