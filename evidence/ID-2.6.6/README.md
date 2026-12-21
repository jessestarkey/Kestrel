# ID-2.6.6: Token Binding and Proof-of-Possession

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-2.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-23 (partial) |

## What Was Done

A token protection policy now accepts only device-bound sign-in tokens from the privileged access workstations and VDI session hosts. It covers Exchange Online, SharePoint Online, and Azure Virtual Desktop from Windows desktop clients. Graph offers the control only in beta, so the policy is posted to Graph like the lifetime policies.

Primary refresh tokens stay bound to each device's TPM, and partner systems present certificates over mutual TLS. Performer and parent organization laptops are not registered in the tenant, so they stay outside the policy. Seven applications keep bearer session cookies, and the register lists each as unbound with its reason.

Verified against Microsoft Learn: the supported devices and resources, and the beta secureSignInSession property. Microsoft's page does not state token protection's availability in US Government clouds.

Items to confirm on a live system:
- That token protection is offered in the Microsoft 365 DoD tenant, and its report-only results, by the Tier 0 administrators by 2029-02-28.
- That the ISSM enters the unbound applications in the risk register.

## Artifacts

| Artifact | Kind |
|---|---|
| [The token protection policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/sessions.tf) and [its OpenTofu tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/tests/sessions.tftest.hcl) | Real, in this repository |
| [The session register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/sessions.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_sessions.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_sessions.py) | Real, in this repository |
| [The AMP](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#7-session-and-risk-based-access), Section 7 | Real, in this repository |
| The applied policy in the tenant | Notional, would exist in a live system |

## How It Was Verified

- The Entra root tests confirm the control is on, scoped to the two device prefixes, and limited to Windows desktop clients.
- The session check fails if the policy leaves out either device class or an application holding a shared session is not listed.
