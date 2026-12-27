# ID-4.2.2: Privileged Access Workstation Deployment and Hardening

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-01, on the demo clock |
| Story | [ID-4.2](https://github.com/jessestarkey/Kestrel/issues/137) |
| Issue | [#139](https://github.com/jessestarkey/Kestrel/issues/139) |
| Performed by | Platform Team (Tier 0 administrators) |
| Approved by | Configuration Control Board |
| Controls supported | AC-6(3) (partial), SC-2 (partial) |

## What Was Done

The Windows 11 privileged access workstations, two in the data center and one at the alternate site, are hardened by [`harden-paw.yml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/harden-paw.yml). It applies the Windows STIG and then the PAW baseline. That baseline limits Edge to the administrative sites and blocks every other site. It also blocks outbound traffic except to the Tier 0 networks at both sites, the resolvers, and HTTPS, which the perimeter's F29 allow-list narrows further. The image carries no mail client or office suite, and App Control for Business allows only listed software.

Conditional Access makes the workstations the only origin for Tier 0. A Tier 0 account's sign-in is blocked from any device that is not compliant, hybrid joined, and named with the KPAW- prefix the Tier 0 build assigns. A Tier 1 account is held to the platform VDI pool the same way.

## Artifacts

| Artifact | Kind |
|---|---|
| [The PAW baseline role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/paw_baseline), [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/harden-paw.yml), and [the settings test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/paw-settings.yml) | Real, in this repository |
| [The administrative origin policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/privileged.tf) and [their tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/tests/privileged.tftest.hcl) | Real, in this repository |
| [The privileged access policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/privileged.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_privileged.py), and [its test of broken policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_privileged.py) | Real, in this repository |
| [AMP, Section 10, Privileged Access Management](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#10-privileged-access-management), version 1.5 | Real, in this repository |
| [Decision CCB-2027-030](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The workstations themselves, and their compliance state in Intune | Notional, would exist in a live system |

## How It Was Verified

- The privileged access check confirms the tier model, the device rules, and the Tier 0 silo against AMP Section 10, and a test proves thirteen broken policies are rejected. Both run in the Validate infrastructure workflow on every change.
- The Entra tests confirm each tier's accounts are blocked everywhere but their own devices, sparing break-glass. The PAW settings test confirms Edge and outbound limits, and every PAW's name prefix.
