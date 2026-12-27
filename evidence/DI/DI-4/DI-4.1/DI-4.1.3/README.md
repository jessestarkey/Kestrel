# DI-4.1.3: Compliance Policy Definitions

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-25, on the demo clock |
| Story | [DI-4.1](https://github.com/jessestarkey/Kestrel/issues/1612) |
| Issue | [#1615](https://github.com/jessestarkey/Kestrel/issues/1615) |
| Performed by | The Platform Team, with the Security Team |
| Approved by | Configuration Control Board, through CMP version 0.21 and CCB-2027-082 |
| Controls supported | CM-6(1) (partial), AC-19(5) (partial) |

## What Was Done

The device compliance register holds each of CMP Section 5's six workstation checks as code, with the script that tests it. The configmgr_compliance role turns each into a Configuration Manager configuration item in one baseline. The Entra root builds an Intune compliance policy for each device class. The workstations' policy requires Configuration Manager's baseline result, BitLocker, Secure Boot, a TPM, code integrity, and Defender. The session hosts' policy holds only the checks Intune evaluates on multi-session hosts.

The disk encryption check carries the AC-19(5) slice. Each policy blocks a failing device at once, with no grace period.

## Artifacts

| Artifact | Kind |
|---|---|
| [The device compliance register](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/device-compliance.yaml) | Real, in this repository |
| [The Configuration Manager baseline role](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/configmgr_compliance/tasks/main.yml) | Real, in this repository |
| [The Intune compliance policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/device-compliance.tf) | Real, in this repository |
| [CMP version 0.21](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#5-device-compliance), Section 5 | Real, in this repository |

## How It Was Verified

- [The device compliance check](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/check_device_compliance.py) fails if a CMP check is missing from the register, or added there without the CMP, or if a check's script cannot report compliance. It also fails if the workstations' policy stops requiring a setting a check names or the baseline's result. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/test_check_device_compliance.py) breaks it 16 ways and the check rejects each.
- The Entra root's OpenTofu tests confirm both policies block at once and the workstations' policy requires the baseline. The ConfigurationManager cmdlet parameters are confirmed on the site server in the pilot.
