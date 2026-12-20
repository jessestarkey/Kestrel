# DI-5.1.3: Application Control

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-5.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-7(5) (partial), CM-11 (full), SC-18 (partial) |

## What Was Done

App Control for Business runs on every Windows server and privileged access workstation, built by the execution_control role. Each policy starts from Microsoft's DefaultWindows example and adds publisher rules for the host's own signed software, scanned from the paths its inventory group lists.

On RHEL, fapolicyd trusts the RPM database and a few named paths per inventory group, such as the HSM client software. Both run in audit mode for Phase 2 and enforce by Phase 3, one host class at a time through a change record. The VDI image takes its policy when the host pools are built, and AKS nodes rely on admission control instead.

Items to confirm on a live system:
- That the App Control policy activates on each Windows Server version through CiTool or the WMI method, and that event 3076 appears in audit mode.
- The fapolicyd settings and trust file on a RHEL test host, and its audit records.

## Artifacts

| Artifact | Kind |
|---|---|
| [The execution and device control baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/execution-control.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/check_execution_control.py), with its test | Real, in this repository |
| [The execution_control role](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/execution_control), [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/set-execution-control.yml), and [its settings test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/execution-control-settings.yml) | Real, in this repository |
| [The CMP](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan), Section 7 | Real, in this repository |
| The first month of audit-mode records | Notional |
