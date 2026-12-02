# ID-2.1.4: Fallback/Step-Up Authenticator Policy

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-10-13, on the demo clock |
| Story | [ID-2.1](https://github.com/jessestarkey/Kestrel/issues/55) |
| Issue | [#59](https://github.com/jessestarkey/Kestrel/issues/59) |
| Performed by | KESTREL ISSM |
| Approved by | Configuration Control Board |
| Controls supported | IA-2(1), IA-2(2) |

## What Was Done

AMP Section 2 allows no fallback authenticator, so a person whose CAC fails has it unlocked or reissued, and KESTREL issues no alternate credential in the meantime. Step-up requires a fresh certificate authentication for four specific actions in the AMP. Those are activating a Tier 0 or Tier 1 role, approving a partner release, approving an agent action that affects a flight, and approving a board change.

The sign-in policies enforce the no-fallback rule, since every Conditional Access policy requires a hardware certificate strength, and legacy clients that cannot present a certificate are blocked. The step-up triggers themselves are enforced by Step-Up Re-Authentication Triggers, ID-2.6.2, in Phase 2.

## Artifacts

| Artifact | Kind |
|---|---|
| [AMP, Section 2, Authentication Policy](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#2-authentication-policy), version 1.1 | Real, in this repository |
| [The Entra sign-in policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/authentication.tf) and [their tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/tests/authentication.tftest.hcl) | Real, in this repository |
| [Decision CCB-2027-023](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The sign-in logs showing legacy clients blocked | Notional, would exist in a live system |

## How It Was Verified

- The Entra tests confirm every sign-in policy requires a hardware certificate strength, and legacy authentication is blocked. They run in the Validate infrastructure workflow on every change.
