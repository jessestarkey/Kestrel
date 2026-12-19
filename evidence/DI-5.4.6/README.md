# DI-5.4.6: EDR Blocking/Enforcement Mode

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-5.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4(7) (partial) |

## What Was Done

Every host sensor now blocks what it finds instead of only reporting it. EDR in block mode is on in the tenant, so Defender for Endpoint remediates malicious behavior its EDR finds after the antivirus engine missed it, without waiting for an analyst. The coverage baseline records each class's sensor as blocking, and the check fails a class left in audit mode or the tenant setting turned off.

Blocking works differently on the two operating systems KESTREL runs. Microsoft offers EDR in block mode on Windows only, and documents it working with Defender Antivirus in active mode, which every Windows host runs. Windows also runs four attack surface reduction rules in block mode, against credential theft from LSASS, ransomware behavior, vulnerable signed drivers, and persistence through WMI. Rules that would stop Ansible or Configuration Manager, such as blocking process creation from WMI, are left off. On RHEL, the real-time engine with behavior monitoring does the blocking, as it has since Phase 1.

The CMP records the block-mode scope and its one exclusion. The hosts running payload vendor software stay passive until the Security Team profiles their software. No other host and no file path is excluded, and a new exclusion is a change the Security Team approves. The daily verification reads each rule's action back on every Windows host.

Microsoft's EDR in block mode FAQ says it recommends turning the feature off where Defender Antivirus is the primary antivirus, while its main page lists active mode as supported. KESTREL turns it on, because it adds post-breach remediation and Microsoft lists no conflict with active mode. The Security Team confirms the recommendation with Microsoft and brings any change back to the board.

Items to confirm on a live system:
- That EDR in block mode is available in the DoD tenant, and Microsoft's current recommendation for hosts where Defender Antivirus is primary.
- Each attack surface reduction rule's GUID against Microsoft's rule reference, and that no rule blocks Ansible or Configuration Manager on a test host.

## Artifacts

| Artifact | Kind |
|---|---|
| [The endpoint coverage baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/coverage.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/check.py), with its test | Real, in this repository |
| [The defender_endpoint role's attack surface reduction rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/defender_endpoint/defaults/main.yml) and [their tasks](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/defender_endpoint/tasks/protection_windows.yml) | Real, in this repository |
| [CMP, Section 7](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#7-endpoint-security-controls) | Real, in this repository |
| The tenant's advanced features page with EDR in block mode on | Notional, would exist in a live system |

## How It Was Verified

- The coverage check fails if a host sensor runs in audit mode, if any class but the payload vendor hosts runs passive, if EDR in block mode is off, or if an attack surface reduction rule does not block.
- Its test proves each of those, and the host protection playbook test confirms every rule's action is block.
