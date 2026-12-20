# DI-5.1.4: Collaborative Computing Device Control

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-5.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-15 (full) |

## What Was Done

Cameras and microphones are off on every Windows host and in the VDI image. The camera policy turns the camera off, no app may reach either device, and Edge refuses both. Remote desktop sessions redirect neither device.

No KESTREL host needs a camera or microphone. Where Windows does use one, it shows its own privacy indicator. Hosts bought for a secure space come without either device, as the PSO decides.

Items to confirm on a live system:
- That a camera and a microphone are refused on a Windows test host and in a VDI session.

## Artifacts

| Artifact | Kind |
|---|---|
| [The execution and device control baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/execution-control.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/check_execution_control.py), with its test | Real, in this repository |
| [The execution_control role](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/execution_control), [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/set-execution-control.yml), and [its settings test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/execution-control-settings.yml) | Real, in this repository |
| [The VDI image hardening script](https://github.com/jessestarkey/Kestrel/blob/main/infra/images/vdi/harden-vdi.ps1) | Real, in this repository |
| [The CMP](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan), Section 7 | Real, in this repository |
