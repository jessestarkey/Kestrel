# ID-4.3.2: Time-Bound Role Eligibility Configuration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-10-24, on the demo clock |
| Story | [ID-4.3](https://github.com/jessestarkey/Kestrel/issues/142) |
| Issue | [#144](https://github.com/jessestarkey/Kestrel/issues/144) |
| Performed by | Platform Team (Tier 0 administrators) |
| Approved by | Configuration Control Board |
| Controls supported | AC-2(6) (partial) |

## What Was Done

Every privileged group membership and Azure role is held as an eligibility, never as standing access. An eligibility lasts at most 90 days, so one the quarterly privileged access review does not renew lapses on its own. An active assignment, made only by a Tier 0 administrator in an emergency, lasts at most 15 days.

The activation ceiling is set per tier: one hour for Tier 0, including Owner and User Access Administrator at the management group, and four hours for Tier 1. AMP Section 10 states the same windows, and the check holds the two together.

## Artifacts

| Artifact | Kind |
|---|---|
| [The privileged access policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/privileged.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_privileged.py), and [its test of broken policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_privileged.py) | Real, in this repository |
| [The PIM for Groups policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/privileged.tf) and [their tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/tests/privileged.tftest.hcl) | Real, in this repository |
| [The Azure role PIM policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/management/privileged.tf) and [their tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/management/tests/management.tftest.hcl) | Real, in this repository |
| [AMP, Section 10, Privileged Access Management](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#10-privileged-access-management), version 1.3 | Real, in this repository |
| [Decision CCB-2027-027](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The eligible assignments in the tenant, and the quarterly review that renews them | Notional, would exist in a live system |

## How It Was Verified

- The privileged access check confirms the file matches AMP Section 10, and a test proves nine broken policies are rejected. Both run in the Validate infrastructure workflow on every change.
- The Entra and management group tests confirm every assignment expires, every activation needs a justification and a fresh certificate sign-in, and Tier 0 takes one hour with approval.
