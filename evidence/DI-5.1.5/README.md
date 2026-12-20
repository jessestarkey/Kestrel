# DI-5.1.5: Browser and Development Tool Extension Control

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-5.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-11 (full) |

## What Was Done

Edge on every Windows host and in the VDI image blocks every extension that is not on its allowlist, which starts empty. Each approval will name the extension, its publisher, its permissions, and its Assets record.

VS Code in the VDI image allows only the extensions the IDE plugin register approves, through its AllowedExtensions policy. The check fails if the image's list differs from the IDE settings.

Items to confirm on a live system:
- That Edge refuses an unapproved extension, and that VS Code honors the AllowedExtensions machine policy, in a VDI session.

## Artifacts

| Artifact | Kind |
|---|---|
| [The execution and device control baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/execution-control.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/check_execution_control.py), with its test | Real, in this repository |
| [The execution_control role](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/execution_control), [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/set-execution-control.yml), and [its settings test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/execution-control-settings.yml) | Real, in this repository |
| [The VDI image hardening script](https://github.com/jessestarkey/Kestrel/blob/main/infra/images/vdi/harden-vdi.ps1) | Real, in this repository |
| [The CMP](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan), Section 7 | Real, in this repository |
