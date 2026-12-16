# ID-2.4.5: Unauthenticated Action Inventory

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-2.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (Marcus Oyelaran, ISSM), with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-14 (full) |

## What Was Done

The ISSM listed every action a person or system can take on KESTREL without a credential. Seven kinds of action remain, each with what it returns and why it must be open. These are the banner, the Entra ID and AD FS sign-in pages, the access proxy's redirect to sign-in, the identity providers' published signing keys, certificate revocation data, and the edge applications' health paths.

KESTREL has no unauthenticated emergency function. A ground control station keeps its operator signed in while its aircraft is airborne, so no action at a station is taken without an identified operator.

The inventory also lists six anonymous paths the platforms ship and KESTREL holds off. Each names the file and setting that holds it off, such as AD FS's IdP-initiated sign-on page and anonymous pulls from the container registry. No action was found that lacked a justification, so none had to be removed.

## Artifacts

| Artifact | Kind |
|---|---|
| [The unauthenticated action inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/unauthenticated.yaml) | Real, in this repository |
| [AMP Section 5](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#5-role-based-access-control-rbacgbac-model) | Real, in this repository |

## How It Was Verified

- [The non-privileged access check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_non_privileged.py) fails if an action lacks a justification, if an edge application's health path or an authority's revocation address is not inventoried, or if a removed path's file no longer holds it off.
- [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_non_privileged.py) proves the check rejects 24 broken copies of the two files, each for its own reason.
