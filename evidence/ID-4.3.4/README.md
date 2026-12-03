# ID-4.3.4: Automatic Expiration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-10-24, on the demo clock |
| Story | [ID-4.3](https://github.com/jessestarkey/Kestrel/issues/142) |
| Issue | [#146](https://github.com/jessestarkey/Kestrel/issues/146) |
| Performed by | Platform Team (Tier 0 administrators) |
| Approved by | Configuration Control Board |
| Controls supported | AC-2(6) (partial) |

## What Was Done

Every activation ends on its own when its window closes, after one hour for Tier 0 and four hours for Tier 1, with no one acting. Eligibilities and emergency active assignments also carry an expiry, so no privileged membership can be made permanent.

In CyberArk, exclusive one-time access checks each account back in when its session ends, and the central policy manager then rotates its password. A credential that was used is therefore never valid again.

## Artifacts

| Artifact | Kind |
|---|---|
| [The privileged access policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/privileged.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_privileged.py), and [its test of broken policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_privileged.py) | Real, in this repository |
| [The PIM for Groups policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/privileged.tf) and [their tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/tests/privileged.tftest.hcl) | Real, in this repository |
| [The Azure role PIM policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/management/privileged.tf) and [their tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/management/tests/management.tftest.hcl) | Real, in this repository |
| [AMP, Section 10, Privileged Access Management](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#10-privileged-access-management), version 1.3 | Real, in this repository |
| [Decision CCB-2027-027](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The expiry events in the PIM audit log | Notional, would exist in a live system |

## How It Was Verified

- The privileged access check confirms the file matches AMP Section 10, and a test proves nine broken policies are rejected. Both run in the Validate infrastructure workflow on every change.
- The Entra and management group tests confirm every assignment expires, every activation needs a justification and a fresh certificate sign-in, and Tier 0 takes one hour with approval.
