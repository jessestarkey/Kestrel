# ID-4.2.3: Tiered Credential Isolation Enforcement

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-01, on the demo clock |
| Story | [ID-4.2](https://github.com/jessestarkey/Kestrel/issues/137) |
| Issue | [#140](https://github.com/jessestarkey/Kestrel/issues/140) |
| Performed by | Platform Team (Tier 0 administrators) |
| Approved by | Configuration Control Board |
| Controls supported | AC-6(2) |

## What Was Done

Each administrator who works across tiers holds a separate account for each one, and each tier's accounts sit in their own synchronized group. In the cloud, Conditional Access keeps each tier's accounts on that tier's devices, so a Tier 0 credential is never entered on a Tier 1 or Tier 2 device.

On premises, [the ad_tiering role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/ad_tiering) builds an enforced authentication policy silo for Tier 0. Its accounts get a Kerberos ticket only from the PAWs, the Tier 0 servers, and the domain controllers, through the ad://ext/AuthenticationSilo claim, and each ticket lasts at most four hours. The role turns on Kerberos armoring, which silos need, and adds Tier 0 accounts to Protected Users. The silo's condition follows Microsoft's documented form, and its cmdlets were checked against the ActiveDirectory module reference.

## Artifacts

| Artifact | Kind |
|---|---|
| [The AD tiering role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/ad_tiering) and [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tier-credentials.yml) | Real, in this repository |
| [The administrative origin policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/privileged.tf) and [their tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/tests/privileged.tftest.hcl) | Real, in this repository |
| [The privileged access policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/privileged.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_privileged.py), and [its test of broken policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_privileged.py) | Real, in this repository |
| [AMP, Section 10, Privileged Access Management](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#10-privileged-access-management), version 1.5 | Real, in this repository |
| [Decision CCB-2027-030](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The silo and its members in Active Directory | Notional, would exist in a live system |

## How It Was Verified

- The privileged access check confirms the tier model, the device rules, and the Tier 0 silo against AMP Section 10, and a test proves thirteen broken policies are rejected. Those include a silo without the domain controllers and an eight-hour ticket, and both run in the Validate infrastructure workflow on every change.
- The PAW settings test confirms the silo holds the PAWs and keeps the four-hour ticket.
