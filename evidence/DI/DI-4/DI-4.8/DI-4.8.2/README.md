# DI-4.8.2: Risk-Based Prioritization Criteria

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-08, on the demo clock |
| Story | [DI-4.8](https://github.com/jessestarkey/Kestrel/issues/263) |
| Issue | [#265](https://github.com/jessestarkey/Kestrel/issues/265) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | RA-5 (partial) |

## What Was Done

VPMP Section 2 places each finding in a tier by four yes-or-no inputs, following the decision model of CISA BOD 26-04. The directive binds civilian agencies, not national security systems, so KESTREL adopts its method and sets its own mapping. The inputs are whether the asset is publicly exposed, whether the flaw is in CISA's KEV catalog, whether CISA Vulnrichment rates it automatable, and whether it rates the technical impact total. A sixteen-row table gives the tier for each combination. A flaw Vulnrichment has not rated counts as automatable with total control until the Security Team rates it.

A tier1 asset, a Tier 0 asset, or an application AI agents call moves up one tier, never into the triage tier. CVSS and EPSS now only order work within a tier. Exposure comes from a new exposure tag: the cloud hub and the DMZ are public, since users reach them from the internet before they sign in, and so is every application the DMZ edge publishes.

An hourly job in Dependency-Track's namespace applies the table to every open ticket in the service desk's VULN project. It reads the KEV catalog and Vulnrichment through the F30 advisory feed allow-list, under its own identity and service desk token, and comments on each ticket with the inputs it used.

## Artifacts

| Artifact | Kind |
|---|---|
| [VPMP version 1.3](https://github.com/jessestarkey/Kestrel/wiki/Vulnerability-and-Patch-Management-Plan#2-risk-based-prioritization), Section 2 | Real, in this repository |
| [The tier table](https://github.com/jessestarkey/Kestrel/blob/main/infra/vpmp/tiers.yaml) and [the tiering job](https://github.com/jessestarkey/Kestrel/blob/main/infra/vpmp/tier.py) | Real, in this repository |
| [The job's CronJob, identity, and network policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/dependency-track/vpmp-tiering.yaml) and [its image](https://github.com/jessestarkey/Kestrel/blob/main/infra/images/containers/vpmp-tiering/Containerfile) | Real, in this repository |
| [The release pipeline's VPMP tags](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/vpmp_clock.py) and [the ticket template](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/dependency-track/jira-template.peb) | Real, in this repository |
| [Decision CCB-2027-076](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) | Real, in this repository |
| The job's runs and its comments on tickets | Notional, would exist in a live system |

## How It Was Verified

- The VPMP check fails unless Section 2's table sets one tier for each of the sixteen combinations and matches the table the job applies.
- The tier test runs 18 cases, among them the move-up limit, CISA's own triage flag, an unrated flaw, and Vulnrichment's file path and SSVC block, read from the format CISA publishes.
- The service desk check fails if the template, the release tags, and the job disagree on a label, or if the job runs less than hourly. It also fails if the job can reach anything but the service desk and its two sources. Dependency-Track's test now rejects 25 broken settings, 7 of them for the job.
