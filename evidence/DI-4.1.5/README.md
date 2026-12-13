# DI-4.1.5: Compliance Remediation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-25, on the demo clock |
| Story | [DI-4.1](https://github.com/jessestarkey/Kestrel/issues/1612) |
| Issue | [#1617](https://github.com/jessestarkey/Kestrel/issues/1617) |
| Performed by | The Tier 0 administrators, with IT Operations |
| Approved by | Configuration Control Board, through CMP version 0.21 and CCB-2027-082 |
| Controls supported | CM-6(2) (partial), AC-19 (partial) |

## What Was Done

Configuration Manager repairs the two checks it safely can: it turns Defender's real-time protection back on, and removes any extra member of the local Administrators group. A workstation failing any check loses Tier 0 sign-in in two places. Entra ID blocks it through the privileged filter, and the enforcement job moves it to the new Quarantined Workstations OU, outside the Tier 0 silo, so it cannot get a Tier 0 Kerberos ticket. The Tier 0 directory role adds every computer in the workstation OU back to the silo when it runs, so the quarantine OU is what keeps it out.

The job moves the workstation back once it passes. A workstation still failing after 24 hours raises a second detection, and IT Operations reimages it.

## Artifacts

| Artifact | Kind |
|---|---|
| [The enforcement job](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/enforce-device-compliance.yml) | Real, in this repository |
| [The quarantine OU](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/ad_structure/defaults/main.yml) | Real, in this repository |
| [The device compliance detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/device-compliance.yaml) | Real, in this repository |
| [CMP version 0.21](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#5-device-compliance), Section 5 | Real, in this repository |
| The first quarantine and reimage records | Notional, would exist in a live system |

## How It Was Verified

- [The device compliance check](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/check_device_compliance.py) fails if the quarantine OU moves inside the silo or the directory stops building it. It also fails if the job acts on another silo, or if the day-long detection stops matching the reimage threshold.
- The device compliance settings test confirms the same against the directory structure and the silo, and ansible-lint checks both playbooks. Both run in the Validate infrastructure workflow.
