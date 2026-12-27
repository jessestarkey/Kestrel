# RS-3.4.3: Exploited-Vulnerability Closure Verification

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-12-31, on the demo clock |
| Story | [RS-3.4](https://github.com/jessestarkey/Kestrel/issues/1264) |
| Issue | [#1267](https://github.com/jessestarkey/Kestrel/issues/1267) |
| Performed by | Owning teams, at the ISSM's direction |
| Approved by | Configuration Control Board, [CCB-2027-159](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-4 (partial) |

## What Was Done

The eradication register now closes the way in on every instance, not only on the compromised host. Each of four entry vectors says how every instance is found and how closure is verified. A vulnerability is closed by an authenticated rescan of every instance, and a misconfiguration by its control's check on every system with the same baseline. An exposed service is closed by a failed reachability test from outside the boundary. A vendor product is closed when the fix is on every deployment and a rescan shows it.

A closed change record or a successful patch job does not count as verification. Where no fix exists, the compensating control goes on the incident record and a VPMP backlog item is ranked from its tier. The vendor coordination steps from batch 14 already close through this activity, and the check holds them to it.

Affected systems return to service only after closure is verified.

## Artifacts

| Artifact | Kind |
|---|---|
| [The eradication register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/eradication.yaml), closure section | Real, in this repository |
| [The vendor coordination steps](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/reporting.yaml) | Real, in this repository |
| [IRP Section 5](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#5-containment-authorities), eradication | Real, in this repository |

## How It Was Verified

- The check confirms each vector names how every instance is found and how a rescan or test verifies it, and none accepts a change record.
- It confirms a missing fix carries a compensating control and a ranked backlog item, and the vendor steps close through this activity.
- The test confirms closure is verified by rescan, an incident without it cannot close, and broken copies are rejected.
