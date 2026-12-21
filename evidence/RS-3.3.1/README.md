# RS-3.3.1: OT/Safety-Critical Asset Containment-Action Risk Classification

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RS-3.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Fleet Operations, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-4(3) |

## What Was Done

The fleet containment ratings rate each fleet asset's containment by what it would do to a flight. Each is rated in two states, with an aircraft under its control airborne or on the ground. A rating is prohibited, operations approval, or Fleet Operations, and none is ever unattended. The ratings cover eight assets and every connected device class in the OT device register.

A station, a launcher, a datalink, or an aircraft is never contained while an aircraft under its control is airborne. An asset whose class cannot be established needs operations approval in both states. Each asset names its consequence and its runbook procedure.

IRP Section 5's fleet table now matches the ratings, with rows added for aircraft and ground segment switch ports. Every fleet device on the spares bench is held as prohibited in the containment register, so SOAR's isolation guard refuses it.

## Artifacts

| Artifact | Kind |
|---|---|
| [The fleet containment ratings](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/fleet-containment.yaml) and [their check](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/check_fleet_containment.py), with its test | Real, in this repository |
| [The containment register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/containment.yaml), with the bench fleet devices | Real, in this repository |
| [IRP, Section 5](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#5-containment-authorities) | Real, in this repository |

## How It Was Verified

- The fleet containment check confirms no rating is unattended, no station, launcher, datalink, or aircraft is contained in flight, and every connected class is rated once.
- It confirms IRP Section 5's fleet table matches the ratings, and every bench fleet device is prohibited in the containment register.
- Its test rejects 16 broken cases, and the containment check still passes with the new entries.
