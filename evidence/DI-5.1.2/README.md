# DI-5.1.2: Device Control

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-5.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | MP-7 (partial), SC-41 (partial) |

## What Was Done

Windows hosts and the VDI image deny every removable storage class by policy, and Bluetooth is off. RHEL hosts never load the USB storage, Bluetooth, FireWire, or Thunderbolt modules, which the execution_control role blocks through modprobe.

The one exception is the media intake station, which reads encrypted government media and writes to none. It is recorded in the baseline with its reason and approval, and any new exception is a change the Security Team must approve.

Items to confirm on a live system:
- That a USB storage device is refused on a Windows test host, in a VDI session, and on a RHEL test host.
- That the media intake station reads encrypted media and refuses writes.

## Artifacts

| Artifact | Kind |
|---|---|
| [The execution and device control baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/execution-control.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/check_execution_control.py), with its test | Real, in this repository |
| [The execution_control role](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/execution_control), [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/set-execution-control.yml), and [its settings test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/execution-control-settings.yml) | Real, in this repository |
| [The VDI image hardening script](https://github.com/jessestarkey/Kestrel/blob/main/infra/images/vdi/harden-vdi.ps1) | Real, in this repository |
| [The CMP](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan), Section 7 | Real, in this repository |
