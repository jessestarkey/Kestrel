# NE-2.7.5: Browser Based Access

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-2.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-17 (partial) |

## What Was Done

Browser access is KESTREL's second authorized remote access type. Developers and program office staff reach their tools through the identity-aware proxy, behind the DMZ's WAF, with no client installed.

The remote access register sets the proxy's session cookie to 8 hours and records the desktop service's HTML5 client as the browser route to a desktop. The CMP now names both types, and a new use needs a board decision.

The check fails if a population on the proxy path has no proxy route, or if the proxy's session outlasts Entra ID's 8-hour sign-in frequency.

Items to confirm on a live system:
- Pomerium's cookie expiry of 8 hours is in its deployed settings. Platform Team, by 2028-08-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The remote access register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/remote-access.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_remote_access.py), with its test | Real, in this repository |
| [CMP Section 10](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan) | Real, in this repository |

## How It Was Verified

- The remote access check passes, and its test rejects a proxy session longer than the sign-in frequency.
