# ID-2.6.3: Session/Token Revocation on Risk Change

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-2.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-12 (partial) |

## What Was Done

A high sign-in or user risk now blocks the user through the existing block policies, and the session register names both as the revoke response. High user risk is also a critical event for continuous access evaluation, so Exchange Online refuses the user's token within minutes. Every other application refuses it at its next token refresh or session end.

No automatic SOAR revocation was added, since IRP Section 5 lets automation take only non-disruptive actions. An analyst still revokes sessions and disables accounts under Automated Containment and Isolation Procedures.

## Artifacts

| Artifact | Kind |
|---|---|
| [The session register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/sessions.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_sessions.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_sessions.py) | Real, in this repository |
| [The AMP](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#7-session-and-risk-based-access), Section 7 | Real, in this repository |

## How It Was Verified

- The session check fails if medium risk revokes, high risk is not blocked for both sign-in and user risk, or a response names a policy the Entra root lacks.
