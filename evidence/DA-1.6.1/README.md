# DA-1.6.1: DRM Policy Classification Mapping

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DA-1.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the foreign disclosure officer |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None of its own, since the outcome's claims rest on binding and revocation |

## What Was Done

Persistent rights are scoped to reports released to a partner nation, CCSD row 4, whose releasability is REL TO that nation. Machine-readable detections and every document inside KESTREL are left unwrapped, each with its reason.

Each nation's sensitivity label is made from one template. It grants every user in the partner's tenant view and print with a watermark, and withholds copy, forward, and edit. Offline access is 7 days, which is also the revocation gap, and each release expires within a year on the foreign disclosure officer's terms. DMP Section 4 states the same values.

Items to confirm on a live system:
- That the label template's rights, offline window, and watermark are configured in the Microsoft 365 DoD tenant's Purview portal.

## Artifacts

| Artifact | Kind |
|---|---|
| [The rights register](https://github.com/jessestarkey/Kestrel/blob/main/infra/dlp/rights.yaml) | Real, in this repository |
| [The DMP](https://github.com/jessestarkey/Kestrel/wiki/Data-Management-Plan), Section 4 | Real, in this repository |
| The label template in the Purview portal | Notional |

## How It Was Verified

The check holds the scope to row 4 and REL TO, the rights to view and print alone, and DMP Section 4 to the offline window, the expiry, and the register.
