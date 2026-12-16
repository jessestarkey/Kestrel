# ID-2.2.3: PIV-Denied and Degraded-Connectivity Fallback

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-2.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | IT Operations, with the Platform Team (Tier 0 administrators) |
| Approved by | Configuration Control Board, through AMP version NEXT and CCB-PENDING |
| Controls supported | IA-5(2) (partial) |

## What Was Done

The credential register names what happens when a card or its status cannot be checked. A lost or forgotten card gets no stand-in credential, and its holder waits for a replacement. A blocked PIN is reset at a CAC PIN reset workstation. When revocation services cannot be reached, each relying party uses its cached data until that data's own next update, and then denies. A ground control station keeps its own list, refreshed daily and before each flight. An outage longer than the cached data lasts falls to break-glass.

AMP Section 2 had said services accept a cached response for 24 hours. DoD sets its own list periods, so that figure could not be enforced, and the section now states the rule above.

## Artifacts

| Artifact | Kind |
|---|---|
| [The credential register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/credentials.yaml) | Real, in this repository |
| [AMP version NEXT](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#2-authentication-policy), Section 2 | Real, in this repository |
| The DoD CRL and OCSP validity periods seen on the live revocation flow | Notional, would exist in a live system |

## How It Was Verified

- [The credential check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_credentials.py) fails if no degraded case ends in break-glass, or AMP Section 2 does not state the degraded procedures. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_credentials.py) breaks each rule.
- It runs in the Validate infrastructure workflow.
