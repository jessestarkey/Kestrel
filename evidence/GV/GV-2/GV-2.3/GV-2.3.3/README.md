# GV-2.3.3: Role-Based Specialized Training

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-06-30, on the demo clock |
| Story | [GV-2.3](https://github.com/jessestarkey/Kestrel/issues/1384) |
| Issue | [#1387](https://github.com/jessestarkey/Kestrel/issues/1387) |
| Performed by | Security Team (ISSM), with each curriculum's owning team |
| Approved by | ISSM Marcus Oyelaran, recorded in [CCB-2027-119](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AT-1 (partial), AT-3 (full) |

## What Was Done

The Security Team and the owning teams set eight role-based curricula in Section 2 of the training procedures. Each applies to entitlement bundles from the AMP's catalog, to privileged tiers from its role catalog, or to both. Each is complete before its role is provisioned and every 12 months after, and each owner wrote it against what the role actually touches.

The curricula cover privileged administrators, the Security Team, developers and data scientists, the ML and Data Teams, and IT Operations' service desk. They also cover analysts and stewards who handle personal information, the staff who receive hardware, and UAS operators and OT maintainers. The last is written in Phase 1, before the spare aircraft arrives and those roles are first filled. Privileged administrators and the Security Team also meet DoDM 8140.03 qualification, which the ISSM confirms in the Access Request. Four bundles carry no curriculum of their own, each with its reason recorded, since their holders hold no technical access or are trained by their own organizations.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Security Awareness and Training Procedures](https://github.com/jessestarkey/Kestrel/wiki/Security-Awareness-and-Training-Procedures), Section 2 | Real, in this repository |
| [The training register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/training.yaml) | Real, in this repository |
| [The training check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_training.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_training.py) | Real, in this repository |
| The curricula's content in Confluence and each person's DoDM 8140.03 qualification record | Notional, would exist in a live system |

## How It Was Verified

- The check fails if any bundle in the entitlement catalog has neither a curriculum nor a recorded reason for none, or has both.
- It fails if a privileged tier in the role catalog has no curriculum, or if the privileged tiers or the Security Team lack one carrying DoDM 8140.03 qualification.
- It fails if a curriculum is due after its role starts, repeats less than every year, or is ready after the phase its first role is filled. It also fails if the privacy charter's role-based privacy training is not a curriculum here.
