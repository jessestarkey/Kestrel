# DI-5.4.9: Unmanaged/Rogue Device Discovery

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-5.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity feeds the existing discovery and network access control claims rather than re-claiming them |

## What Was Done

Defender for Endpoint's device discovery now runs in standard mode from the onboarded hosts, and a daily job reconciles what it finds against the inventory. Standard mode listens and also probes, so the coverage baseline places every data center, alternate site, and operating site network as monitored or excluded. Four groups are excluded with their reasons: the out-of-band management networks, the IT/OT DMZ, the StorageGRID segments, and each operating site's ground segment, where discovery only listens.

The job runs a query through the Defender for Endpoint API in the DoD environment for every device that is not onboarded. It then sorts each device into one of three results. First, a coverage gap, which is an inventory host whose class should carry a sensor. Second, an unrecorded device, which no inventory record matches by name or address. Third, a recorded device that carries no sensor by design, such as a firewall or a management controller, which raises nothing. The first two reach Splunk as a medium finding for the Platform Team, and a second detection raises a low finding if the job stops running.

Building the reconciliation found a gap in the coverage baseline. The RHEL classes' sensor method was an unquoted YAML value, so the check read it as `image` and never confirmed that onboarding reached those hosts. Quoting it showed that the PostgreSQL server for Ansible Automation Platform, `dc-aapdb-01`, was outside the onboarding and verification playbooks. Both playbooks now reach it, and the daily verification covers it.

Microsoft documents standard and basic discovery, network exclusions, and the onboarding status values the query reads. It does not state device discovery's availability in a DoD tenant.

Items to confirm on a live system:
- That device discovery runs in the DoD tenant, and the exclusions as the portal shows them.
- The Advanced Hunting API's response shape and the token audience for `api-gov.securitycenter.microsoft.us`.
- The first day's reconciliation results.

## Artifacts

| Artifact | Kind |
|---|---|
| [The device discovery settings in the coverage baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/coverage.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/check.py), with its test | Real, in this repository |
| [The discovery query](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/queries/unmanaged-devices.kql), [the reconciliation](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/unmanaged.py) with its test, and [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/find-unmanaged-devices.yml) | Real, in this repository |
| [The unmanaged device detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/endpoint-indicators.yaml) and [their source](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml) | Real, in this repository |
| The tenant's device discovery settings, and the first run's results | Notional, would exist in a live system |

## How It Was Verified

- The coverage check fails if discovery runs in basic mode, if a segment is neither monitored nor excluded, if one is placed twice, or if an exclusion gives no reason.
- The reconciliation test sorts seven devices, among them a domain controller with no sensor, a management controller matched by address, and an unknown laptop, and confirms the result file holds only the findings and a run line.
