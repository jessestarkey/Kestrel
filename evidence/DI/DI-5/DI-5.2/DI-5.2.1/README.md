# DI-5.2.1: Behavioral Anti-Malware

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-01, on the demo clock |
| Story | [DI-5.2](https://github.com/jessestarkey/Kestrel/issues/282) |
| Issue | [#283](https://github.com/jessestarkey/Kestrel/issues/283) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, CCB-2027-093 |
| Controls supported | SI-3 (partial) |

## What Was Done

The Defender for Endpoint role onboarded every host but set only the engine's enforcement level. It now writes the full Defender Antivirus policy for Red Hat Enterprise Linux into the managed settings file. The engine runs in real time with behavior monitoring, scans after each signature update, and blocks potentially unwanted applications. Users cannot allow or restore a detected file. Cloud protection is on, and only files Microsoft rates safe are sent for analysis. A daily quick scan and a weekly full scan run at low priority.

Hosts running payload vendor software keep their engine passive, where behavior monitoring cannot run, until the Security Team profiles that software. The settings test renders the file for both kinds of host.

The privileged access workstations applied no STIG Group Policy at all. Their hardening playbook now applies the DISA Windows 11, Defender Antivirus, Defender Firewall, and Edge STIG GPOs, and the server image already applied the Defender Antivirus STIG.

Every endpoint class in the coverage register now names its operating system and its engine mode. AKS nodes run no engine and wait for DI-5.2.5's container protection in Phase 2. The check fails on any class without a real-time engine or a note saying why.

A daily playbook asks each host whether its engine, behavior monitoring, and tamper protection are on, and fails any host whose signatures are more than a day old. Splunk raises a high alert for every detection or failed remediation, and a medium alert when signature updates fail.

Items to confirm on a live system:
- That `mdatp health` reports each field as the verification playbook expects on the installed agent version.
- The folder names inside the DISA Windows 11 STIG GPO package the PAW playbook applies.
- The Splunk add-on's sourcetype and field names for streamed Advanced Hunting DeviceEvents.
- The first day's verification results across every host group.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Defender for Endpoint role's settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/defender_endpoint/defaults/main.yml), [its managed settings template](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/defender_endpoint/templates/mdatp_managed.json.j2), and [its settings test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/defender-endpoint-settings.yml) | Real, in this repository |
| [The daily verification playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/verify-endpoint-protection.yml) | Real, in this repository |
| [The PAW hardening playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/harden-paw.yml) | Real, in this repository |
| [The endpoint coverage register](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/coverage.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/check.py), with its test | Real, in this repository |
| [The endpoint protection detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/endpoint-protection.yaml) | Real, in this repository |
| [The CMP](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan), Section 7, version 0.23 | Real, in this repository |
| The first verification run, and the first detection alert reaching the Security Team | Notional |
