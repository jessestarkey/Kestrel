# ID-2.6.4: Continuous Access Evaluation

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

Continuous access evaluation runs in its standard mode, and the check fails any Entra policy that changes it. Strict location enforcement stays off, because Entra ID and a service can see different addresses for one client.

The register lists every single sign-on application and how soon a revocation reaches it. Exchange Online takes the signal, the only service in Microsoft 365 DoD that does. The identity-aware proxy refreshes its Entra ID token each hour and ends its session on a failed refresh. The other applications keep their own sessions for at most eight hours, and the consoles keep none.

Verified against Microsoft Learn and Pomerium's documentation: the critical events, the US Government scope, the strict location caveat, and Pomerium's refresh behavior and 14-hour default cookie.

Items to confirm on a live system:
- Pomerium's cookie_expire set to 8h, by the Platform Team by 2029-02-28.
- That Exchange Online refuses a revoked token in the DoD tenant, by the Tier 0 administrators by 2029-02-28.

## Artifacts

| Artifact | Kind |
|---|---|
| [The session register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/sessions.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_sessions.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_sessions.py) | Real, in this repository |
| [The AMP](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#7-session-and-risk-based-access), Section 7 | Real, in this repository |
| Pomerium's running configuration | Notional, would exist in a live system |

## How It Was Verified

- The session check fails if an application is unlisted, a console keeps a session, the proxy refreshes slower than the token lifetime, or its cookie outlasts the mission session.
