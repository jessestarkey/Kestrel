# ID-4.6.1: Emergency Access Account Creation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-21, on the demo clock |
| Story | [ID-4.6](https://github.com/jessestarkey/Kestrel/issues/160) |
| Issue | [#161](https://github.com/jessestarkey/Kestrel/issues/161) |
| Performed by | Owen Pritchard and Lena Marsh, Tier 0 administrators, with the ISSOs as custodians |
| Approved by | Configuration Control Board, through AMP version 2.0 |
| Controls supported | AC-2(2) (partial), CP-13 (partial) |

## What Was Done

KESTREL has five break-glass accounts in two sets, recorded in one register. The cloud set is two cloud-only accounts holding Global Administrator, the only accounts that do. The directory set is a Domain Admin account, each domain controller's restore mode password, and a local administrator on each privileged access workstation. The ground segment set is built in Phase 3, when the stations join the boundary.

Every credential is split between two custodians and sealed in the data center and at the alternate site. A Tier 0 administrator holds one half and an ISSO the other, and each has a named alternate, so four different people stand behind each set. Ansible creates the directory accounts with passwords it never keeps, and the custodians set the sealed passwords at the console, each typing one half.

## Artifacts

| Artifact | Kind |
|---|---|
| [The break-glass register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/break-glass.yaml) | Real, in this repository |
| [The cloud accounts and their group](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/break-glass.tf) | Real, in this repository |
| [The directory account role](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/break_glass/tasks/main.yml) | Real, in this repository |
| [AMP version 2.0](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#11-emergency-access), Section 11 | Real, in this repository |
| The accounts in the tenant and the directory, and the sealed envelopes in both safes | Notional, would exist in a live system |

## How It Was Verified

- [The break-glass check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_break_glass.py) fails if a set's custodians and alternates are not four different people, or if the first is not a named Tier 0 administrator and the second an appointed ISSO. It also fails if the Ansible role builds a different account from the register. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_break_glass.py) breaks each rule.
- The Entra root's OpenTofu tests confirm exactly two cloud accounts, each holding Global Administrator on the onmicrosoft.us domain.
- Both run in the Validate infrastructure workflow.
