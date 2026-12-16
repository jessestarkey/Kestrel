# ID-2.3.1: SSO Planning

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-27, on the demo clock |
| Story | [ID-2.3](https://github.com/jessestarkey/Kestrel/issues/70) |
| Issue | [#71](https://github.com/jessestarkey/Kestrel/issues/71) |
| Performed by | Platform Team (Ruth Castellanos, chief engineer), with Priya Raman (ISSO) |
| Approved by | Configuration Control Board, through AMP version NEXT and CCB-2027-095 |
| Controls supported | IA-2(10) (full, with SSO Configuration) |

## What Was Done

KESTREL chose OIDC as its federation protocol, with SAML allowed only for a COTS product that supports nothing else. Cloud applications federate with Entra ID, and data center applications with an AD FS farm on the on-premises directory, which has a node at the alternate site. Every application now joins single sign-on at intake, before it is first deployed.

The single sign-on register records each inventory application's identity provider, protocol, session class, endpoints, consuming library, and admitted groups. It also records the applications reached through another application and those with no sign-in, each with a reason. Three session classes set the sharing scope. Mission and user applications share one sign-on for up to eight hours, and administrative consoles never share it and ask for a fresh sign-in at every visit.

AMP Section 8 now states the protocol rule, the session scope, the three onboarding steps, and the protocol profile. It links the register as the record of each federation.

## Artifacts

| Artifact | Kind |
|---|---|
| [The single sign-on register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/sso.yaml) | Real, in this repository |
| [AMP Section 8](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#8-sso-and-federation) | Real, in this repository |
| Each application's onboarding record, with its negative protocol tests | Notional, would exist in a live system |

## How It Was Verified

- [The single sign-on check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_sso.py) fails if an inventory application has no entry, if an application uses the wrong identity provider for where it runs, or if SAML is used without a reason. It also fails if AMP Section 8 stops linking the register or stating the protocol rule.
- [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_sso.py) proves the check rejects 30 broken copies of the register, each for its own reason.
