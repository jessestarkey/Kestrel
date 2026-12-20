# AP-4.6.2: Progressive Delivery and Automated Abort on Security Signal

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-4.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with each owning team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None of its own, since the rollback path carries the outcome's CP-10(4) mapping |

## What Was Done

A new release runs beside the fielded one as a canary, and the Istio mesh widens it at 5, 25, 50, and 100 percent. Each step bakes for 20 minutes on at least 200 canary requests.

The promotion criteria name authentication failures, authorization denials, grants to a role the route does not allow, server errors, and the team's error signatures. Each rate is compared with the fielded release's. Runtime protection events join from Phase 4. A failed criterion sets the weight back to the fielded release and scales the canary to zero.

## Artifacts

| Artifact | Kind |
|---|---|
| [The promotion criteria](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/progressive.yaml) | Real, in this repository |
| [The progressive deployment script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/progressive.py) | Real, in this repository |
| [The progressive deployment job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/bundle-integrity.gitlab-ci.yml) | Real, in this repository |
| The [ASP](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 5, progressive delivery | Real, in this repository |
| The first canary rollout's job log | Notional |

## How It Was Verified

- The delivery check confirms the steps widen strictly to full traffic, each bakes, and authentication and authorization are security criteria compared with the fielded release.
- Its test confirms a doubled denial rate aborts, one grant to a denied role aborts, a thin window rebakes once, and a failure at the second step reverses to the fielded release.
