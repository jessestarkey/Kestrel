# DI-4.8.1: Patch/Vulnerability Remediation SLA Policy

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-08, on the demo clock |
| Story | [DI-4.8](https://github.com/jessestarkey/Kestrel/issues/263) |
| Issue | [#264](https://github.com/jessestarkey/Kestrel/issues/264) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | SI-2 (partial), SI-2(3) (partial) |

## What Was Done

VPMP version 1.3 sets KESTREL's remediation deadlines by tier rather than by severity. There are five tiers: 3 days with forensic triage, 3 days, 14 days, 60 days, and the next planned upgrade, which is held to 180 days so every finding has a date. The clock starts at discovery, or at the date CISA added the flaw to its Known Exploited Vulnerabilities (KEV) catalog if that is earlier. A deadline moves when its inputs do, so a new KEV listing or an asset becoming public shortens it, and the new deadline still counts from the original start.

The first tier is for a known exploited flaw that gives total control, or one CISA marks for forensic triage. Within the same 3 days, the owning team and the Security Team list the affected assets, collect evidence before patching, patch or isolate, and search Splunk and Defender for Endpoint for the flaw's indicators. Any sign of compromise opens an incident under the Incident Response Plan's investigation procedure. Fielded dependencies, AI training pins, and the fleet follow the same tiers, with the fleet's clock still starting at the manufacturer's validated fix.

## Artifacts

| Artifact | Kind |
|---|---|
| [VPMP version 1.3](https://github.com/jessestarkey/Kestrel/wiki/Vulnerability-and-Patch-Management-Plan#1-remediation-timeframes-by-asset-class), Section 1 | Real, in this repository |
| [The tier table](https://github.com/jessestarkey/Kestrel/blob/main/infra/vpmp/tiers.yaml), with each tier's deadline | Real, in this repository |
| [The service desk's due-date rule](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/vpmp-due-dates.yaml) for untiered tickets | Real, in this repository |
| [Decision CCB-2027-076](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) | Real, in this repository |
| The Automation for Jira rule as configured in the service desk | Notional, would exist in a live system |

## How It Was Verified

- The VPMP check fails if Section 1's deadlines differ from the tier table the job applies, or if they do not lengthen from the first tier to the last. It also fails if the first tier's forensic triage does not hand a sign of compromise to `RS-2.2`. Its test rejects 8 broken plans.
- The service desk check fails if an untiered ticket takes anything but the shortest deadline. The tier test confirms the clock starts at the earlier of discovery and the KEV listing.
