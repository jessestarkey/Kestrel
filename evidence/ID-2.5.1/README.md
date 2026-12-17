# ID-2.5.1: Adaptive, Risk-Based Access Tool Deployment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-2.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team (Tier 0 administrators) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-3(13) (partial), AC-2(11) (partial) |

## What Was Done

Entra Conditional Access is KESTREL's policy engine, and the risk policies from Entra ID Protection were already in place. What was missing was device posture for the performer's and the parent organization's devices, which KESTREL does not manage.

Both parties delivered the same arrangement (see [the performer's record](delivery-performer-device-feed.md) and [the parent organization's record](delivery-parent-org-devices.md)). Each routes its managed devices' KESTREL traffic through an egress that admits a device only while its posture check passes, and quarantines a failing device within 15 minutes.

The Entra root now builds a named location for each party's egress and a policy that blocks that party's people from anywhere else. The performer's policy covers the proxy and the desktops, and the program office policy covers the proxy alone. Neither location is marked trusted, so it lowers no other policy's bar.

Two other designs were rejected. Cross-tenant device trust needs guest accounts, and performer users are KESTREL member accounts. Conditional Access reads device attributes only on devices KESTREL manages.

Items to confirm on a live system:
- Each party's egress ranges, which are notional here. Program Office (PMO ISSE), by 2028-08-31.
- Continuous access evaluation's strict location enforcement in Azure Government. Platform Team (Tier 0 administrators), by 2028-08-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The adaptive access register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/adaptive-access.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_adaptive_access.py), with its test | Real, in this repository |
| [The adaptive access policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/adaptive-access.tf), with their tests | Real, in this repository |
| [The performer's delivery](delivery-performer-device-feed.md) and [the parent organization's](delivery-parent-org-devices.md) | Notional |

## How It Was Verified

- The Entra root's tests prove each party's policy blocks every location but its egress, covers the right applications, and excludes break-glass accounts.
- The adaptive access check passes, and its test rejects a party group the root lacks, an unsigned agreement, and an egress inside KESTREL's own addresses.
