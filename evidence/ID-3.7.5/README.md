# ID-3.7.5: Credential Rotation via Maintenance Windows

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [ID-3.7](https://github.com/jessestarkey/Kestrel/issues/126) |
| Issue | [#131](https://github.com/jessestarkey/Kestrel/issues/131) |
| Performed by | IT Operations, with Fleet Operations |
| Approved by | Configuration Control Board, [CCB-2027-166](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-5 (partial) |

## What Was Done

Fleet credentials now rotate only inside the Tuesday maintenance window, 02:00 to 06:00 UTC. A CyberArk platform named KESTREL-GroundSegment-Window holds periodic change every 90 days, limited to those days and hours, and changes a credential after each checkout.

Replaced defaults and gateway credentials rotate on that platform. Device certificates keep the aircraft and station profile, valid for 730 days and renewed 90 days before expiry. Per-device rotation dates were rejected, since each would need a placeholder date the check cannot read.

Items to confirm on a live system:
- The CyberArk platform parameter names for the execution days and hours, which were not confirmed from the vendor documentation.
- That a change outside the window queues for the next Tuesday rather than failing.

## Artifacts

| Artifact | Kind |
|---|---|
| [The OT device register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/ot-devices.yaml), rotation section | Real, in this repository |
| [The OT device check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_ot_devices.py), rule 8 | Real, in this repository |
| [AMP Section 3](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#3-credential-lifecycle), rotation in maintenance windows | Real, in this repository |
| The KESTREL-GroundSegment-Window platform in CyberArk | Notional, would exist in a live system |

## How It Was Verified

- The OT device check confirms rotation falls inside the window, at most every 90 days, and that AMP Section 3 names the platform.
- Its test rejects a rotation outside the window, an interval over 90 days, and a certificate off its profile.
