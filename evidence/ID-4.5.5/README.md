# ID-4.5.5: Window Extension and Escalation Process

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-05-22, on the demo clock |
| Story | [ID-4.5](https://github.com/jessestarkey/Kestrel/issues/152) |
| Issue | [#157](https://github.com/jessestarkey/Kestrel/issues/157) |
| Performed by | Fleet Operations, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-183](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

An extension is now a fresh decision. Fleet Operations' operations lead and an ISSO, two different people, approve it before the window ends. It lasts at most two hours, on the zone model's new extension schedule from 06:00 to 08:00 UTC, and a window has at most one.

The ground-segment root takes the extended site as a variable. For that site only, it adds a copy of each window rule on the extension schedule, reaching only that site's stations and launcher. With no extension, no rule names the schedule. The conduit detection counts these copies as conduit rules.

Work that would run longer stops. The device returns to its state before the window, and the rest waits for the next window or an emergency change. AMP Section 10 records the process.

## Artifacts

| Artifact | Kind |
|---|---|
| [The ground-segment root](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ground-segment/main.tf), extension rules, with its tests | Real, in this repository |
| [The zone model](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-zones.yaml), the extension schedule | Real, in this repository |
| [The window decision script](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/maintenance_window.py), extend | Real, in this repository |

## How It Was Verified

- The root's tests confirm no rule names the extension schedule by default, and that an extension at os1 copies only its two window rules, for os1 alone.
- They confirm an extension naming a site the zone model lacks fails the plan.
- The script's test refuses one approval, two approvals from one person, an overlong extension, a second one, and one asked after the window ends.
