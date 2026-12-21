# ID-2.6.2: Step-Up Re-Authentication Triggers

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-2.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-11 (partial), IA-10 (partial) |

## What Was Done

A new Conditional Access policy asks a user rated medium risk for a fresh certificate sign-in at every token request. It joins the existing medium sign-in risk policy, so a risk that rises while a session runs steps the session up rather than ending it.

The policy follows Microsoft's own pattern of user risk with sign-in frequency set to every time. AMP Section 7's decision table and the adaptive access register both carry the new row.

Items to confirm on a live system:
- The policy in report-only mode first, then enforced, by the Tier 0 administrators by 2029-02-28.

## Artifacts

| Artifact | Kind |
|---|---|
| [The medium user risk policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/authentication.tf), from [the authentication register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/authentication.yaml), and [the adaptive access register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/adaptive-access.yaml) | Real, in this repository |
| [The AMP](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#7-session-and-risk-based-access), Section 7 | Real, in this repository |
| The applied policy in the tenant | Notional, would exist in a live system |

## How It Was Verified

- The Entra root tests confirm the policy targets medium user risk, asks every time, and spares the break-glass accounts.
- The adaptive access, identity threat, and session checks hold the policy to the AMP.
