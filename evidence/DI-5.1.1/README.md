# DI-5.1.1: Attack Surface Reduction

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-11-06, on the demo clock |
| Story | [DI-5.1](https://github.com/jessestarkey/Kestrel/issues/277) |
| Issue | [#278](https://github.com/jessestarkey/Kestrel/issues/278) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-147](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-7(2) (partial), SC-18 (partial) |

## What Was Done

Every Windows host now runs ten more attack surface reduction rules in block mode, beside the four already on for EDR blocking. The defender_endpoint role applies each by Microsoft's rule GUID. They stop Office applications from creating child processes, executable content, or code in other processes, and stop obfuscated scripts, script downloads, executable email content, unsigned processes from USB, and Adobe Reader child processes.

Two rules stay off, each with its reason in the execution and device control baseline. One blocks process creation from WMI, which Ansible and Configuration Manager need, and the other duplicates the program's own allowlist. The check fails a rule the baseline blocks that the role does not apply.

Items to confirm on a live system:
- Each rule GUID against Microsoft's attack surface reduction rule reference, as the DoD tenant shows it.
- That the rules report in block mode on a Windows test host, with no block on the program's own tools.

## Artifacts

| Artifact | Kind |
|---|---|
| [The execution and device control baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/execution-control.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/check_execution_control.py), with its test | Real, in this repository |
| [The defender_endpoint role](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/defender_endpoint/defaults/main.yml), with its rules | Real, in this repository |
| [The CMP](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan), Section 7 | Real, in this repository |
