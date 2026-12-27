# ID-1.4.2: Identity Platform Protection Tool Hardening

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-17, on the demo clock |
| Story | [ID-1.4](https://github.com/jessestarkey/Kestrel/issues/21) |
| Issue | [#23](https://github.com/jessestarkey/Kestrel/issues/23) |
| Performed by | Owen Pritchard and Lena Marsh, Tier 0 administrators |
| Approved by | Configuration Control Board, through AMP version 1.9 |
| Controls supported | CM-6 (partial) |

## What Was Done

KESTREL's Entra ID tenant is now held to CISA's SCuBA baseline for Microsoft Entra ID. A baseline file lists each of its 35 policies once, with how KESTREL meets it. Of the 35, 20 are met, 6 have nothing to act on in KESTREL, and 9 wait on the outcomes that will meet them, such as Device Compliance and Emergency Access.

The Entra root now sets the tenant settings it can through the Microsoft Graph provider. Only admins and guest inviters can invite guests, guests get the most restricted role, and users cannot register applications. SMS, voice, email, and Microsoft Authenticator are disabled, since every population signs in with a hardware certificate.

ScubaGear reads the live tenant each quarter, with its DoD setting. CISA has not formally tested its DoD endpoints, so the first run confirms them.

## Artifacts

| Artifact | Kind |
|---|---|
| [The tenant baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/tenant-baseline.yaml) | Real, in this repository |
| [The tenant settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/tenant.tf) | Real, in this repository |
| [AMP version 1.9](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#2-authentication-policy), Section 2 | Real, in this repository |
| The settings in the tenant and the first ScubaGear report | Notional, would exist in a live system |

## How It Was Verified

- [The identity threat check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_identity_threat.py) fails if a SCuBA policy is missing or listed twice, or a met policy cites a file or setting that does not exist. It also fails if a gap names an unknown or finished outcome, or a disabled method the baseline relies on is turned back on. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_identity_threat.py) breaks each rule.
- The Entra root's OpenTofu tests confirm the phone and mailbox methods are disabled.
- Both run in the Validate infrastructure workflow.
