# DI-3.2.6: Managed Endpoint and Mobile Device Baselines

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2030-08-31, on the demo clock |
| Story | [DI-3.2](https://github.com/jessestarkey/Kestrel/issues/226) |
| Issue | [#2776](https://github.com/jessestarkey/Kestrel/issues/2776) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, CCB-2027-093 |
| Controls supported | CM-2 (partial), CM-6 (partial), CM-7 (partial) |

## What Was Done

SABER 2.0 added this activity after the ATO decision. KESTREL's physical end-user devices are its privileged access workstations, and their baseline was built on 2028-03-01. The hardening playbook applies the DISA Windows 11, Defender Antivirus, Defender Firewall, and Edge STIG GPOs to every workstation.

KESTREL has no mobile devices, as the SCTM records for AC-19, so the mobile device management slice does not apply.

Kendra Voss, ISSO, outside the work, verified this record against its artifacts on 2030-08-31, reading each cited file and plan section, as standing term A14 requires.

## Artifacts

| Artifact | Kind |
|---|---|
| [The PAW hardening playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/harden-paw.yml) and [its baseline role](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/paw_baseline/tasks/main.yml) | Real, in this repository |
| The applied GPOs on each workstation | Notional |
