# ID-2.6.5: Session and Token Lifetime Policy

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-2.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Owen Pritchard and Lena Marsh, Tier 0 administrators, with Fleet Operations for the VDI image |
| Approved by | Configuration Control Board, through AMP version NEXT and CCB-PENDING |
| Controls supported | AC-12 (partial), IA-11 (partial), SC-23 (partial), AC-2(5) (partial) |

## What Was Done

Every population's Conditional Access policy now asks for a fresh certificate sign-in after eight hours, and the browser never keeps a session after it closes. The tenant's default token lifetime policy fixes access tokens at one hour. Entra ID has no idle timeout of its own, so idle is enforced where a session runs. Microsoft 365's web apps sign a user out after 15 idle minutes. The VDI image disconnects an idle session at 15 minutes, ends it 15 minutes later, and ends any session at eight hours. Privileged sessions keep their PIM activation windows of one hour for Tier 0 and four for Tier 1.

AMP Section 7 had said refresh tokens are bound to the device. That binding is Token Binding and Proof-of-Possession, a Phase 2 activity, so the section now says so.

## Artifacts

| Artifact | Kind |
|---|---|
| [The session register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/sessions.yaml) | Real, in this repository |
| [The token and idle timeout policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/sessions.tf) | Real, in this repository |
| [The sign-in frequency settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/authentication.tf) | Real, in this repository |
| [The VDI hardening script](https://github.com/jessestarkey/Kestrel/blob/main/infra/images/vdi/harden-vdi.ps1) | Real, in this repository |
| [AMP version NEXT](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#7-session-and-risk-based-access), Section 7 | Real, in this repository |
| The applied tenant policies and a rebuilt VDI image | Notional, would exist in a live system |

## How It Was Verified

- [The session check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_sessions.py) fails if any session class differs from AMP Section 7, a PIM window differs, or the sign-in frequency differs from the user session. It also fails if access tokens last more than an hour, or the VDI image sets other limits. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_sessions.py) breaks each rule.
- The Entra root's OpenTofu tests confirm the sign-in frequency, browser, token, and idle settings.
- Both run in the Validate infrastructure workflow.
