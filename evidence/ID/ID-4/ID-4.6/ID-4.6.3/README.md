# ID-4.6.3: Emergency Session Scope and Time-Boxing

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-21, on the demo clock |
| Story | [ID-4.6](https://github.com/jessestarkey/Kestrel/issues/160) |
| Issue | [#163](https://github.com/jessestarkey/Kestrel/issues/163) |
| Performed by | Owen Pritchard and Lena Marsh, Tier 0 administrators, with the ISSOs as custodians |
| Approved by | Configuration Control Board, through AMP version 2.0 |
| Controls supported | AC-2(2) (partial) |

## What Was Done

A scheduled task on every domain controller and privileged access workstation checks every 15 minutes and logs off any break-glass session older than four hours. It covers the directory account, the workstation administrator, and a domain controller's local Administrator, which exists only as its restore mode account. Each logoff writes an event to the host's Application log.

The cloud accounts sit in a cloud-only group that every Conditional Access policy excludes, so a policy error or an Entra ID Protection outage cannot lock them out. The group is built in the Entra root rather than synchronized, so its membership never depends on Active Directory. Their sessions end when the custodians revoke them and reset the credential at the close of recovery.

## Artifacts

| Artifact | Kind |
|---|---|
| [The break-glass register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/break-glass.yaml) | Real, in this repository |
| [The session limit role](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/break_glass/defaults/main.yml) and [its script](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/break_glass/files/Stop-BreakGlassSession.ps1) | Real, in this repository |
| [The Conditional Access exclusions](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/authentication.tf) | Real, in this repository |
| [AMP version 2.0](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#11-emergency-access), Section 11 | Real, in this repository |
| The scheduled task on each console | Notional, would exist in a live system |

## How It Was Verified

- [The break-glass check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_break_glass.py) fails if any Conditional Access policy omits the break-glass exclusion, if the exclusion names anything but the cloud-only group, or if the role's session limit differs from the register's. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_break_glass.py) breaks the limit.
- A playbook test confirms the four-hour limit and that every break-glass account is covered.
- The Entra root's OpenTofu tests confirm each policy excludes the cloud-only group by its own ID.
- All three run in the Validate infrastructure workflow.
