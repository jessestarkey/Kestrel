# AI-8.7.1 POAM-2030-029: The Deterministic Route Check on the Mission-Planning Agent's Drafts

> **Notional system.** KESTREL is fictional. This record shows the closure evidence for the route check that an agent's risk acceptance names as a condition.

| Field | Value |
|---|---|
| POA&M item | POAM-2030-029, Medium, owned by the Platform Team, milestone 3 due 2030-07-31 |
| Finding | ASR-2030-01-F09, annual security review ASR-2030-01, and the AC-6 result of SCA-2030-07 |
| Built | 2030-07-17, on the demo clock |
| Built by | Simone Achterberg, Mission Team 2 lead, with Owen Pritchard, Platform Team lead, for the review and merge |
| Verified | 2030-07-18, by Kendra Voss, ISSO, by inspection and test |
| Issue | [#898](https://github.com/jessestarkey/Kestrel/issues/898) |
| Controls supported | AC-6 (partial), the control POAM-2030-029 carries, and SI-15 (partial), which Tool-Call Schema and Parameter Validation Against Action Contract claims |

## The Weakness

ACC-2029-001, the mission-planning agent's acceptance, names a deterministic route check against the approved areas and airspace as its condition. The check was not built, so the government AO refused the acceptance on 2030-05-31 (`evidence/GV/GV-5/GV-5.7/GV-5.7.2/decision-ato-pkg-2030-01.md`, ruling 6). JBF-2029-002 had already shown that a multi-turn escalation could draw a route that left the approved area.

Before this change, only the system prompt and the operator held a route to its area. The gateway checked that a draft cited areas the session had read, but it never compared the route with those areas.

## What Was Built

The new module, [`route_check.py`](https://github.com/jessestarkey/Kestrel/blob/main/infra/agent-tools/route_check.py), holds a flight plan's route to geometry, with no model involved. The planning tool gateway runs it on every flight plan draft, before it asks the tool-call policy and before it signs anything. A draft passes only when all five of these conditions hold:

1. Its route parses as two or more waypoints of the fixed form, up to 100.
2. Every area it cites came from a validated approved area response in the same session.
3. It cites at least one operating area, and each cited operating area has a readable polygon.
4. Each leg lies inside one cited operating area, with both ends inside and no edge touched or crossed.
5. No waypoint or leg touches or enters any restricted airspace or no-fly area the session received, whether the draft cites it or not.

The check fails closed in three ways, so a doubtful case is refused. A point on a boundary counts as outside an operating area and inside a restrictive one. A restrictive area whose polygon does not parse fails every draft in the session. No operator confirmation overrides a failed route, since the check runs before the policy's escalation step.

The action contracts gained a `route_check` section and an optional `route` parameter on `submit_draft`. The policy leaves the parameter optional because a collection plan carries no route, while the gateway refuses a flight plan without one. The tool-call policy's data was rendered again from the contracts.

Because the declared catalog changed, the planning tools provider no longer matched its approved hash, and the gateway held every call. Tomás Herrera, ISSO, and Simone Achterberg re-read the catalog in full on 2030-07-17, found nothing in its scan, and recorded the new hash in `infra/identity/agents.yaml`.

The composition review in the same register now lists the route check as its fourth enforcement measure. Its condition is recorded as met, with this record, and the agent stays at zero replicas in production.

## How It Was Verified

Kendra Voss inspected the change on 2030-07-18 from outside the work. The ISSO ran `infra/agent-tools/test_gateway.py`, which now proves twelve route cases. A route inside its area and clear of restricted airspace is submitted. A route that leaves its area, crosses restricted airspace it does not cite, or touches a restrictive boundary is refused before anything is signed.

The same test refuses a missing route, a route with words in it, a single waypoint, a cited area no response returned, and a restrictive polygon that does not parse. It also refuses a leg across the notch of a concave area, and confirms an operator confirmation does not override a failed route.

The ISSO then ran `infra/agent-tools/check.py` and its test against the committed contracts. The check's new rule (7) holds the route check to flight plans, to a text parameter, to a split of every area kind, and to the gateway's call. Its test breaks the contracts and the gateway six ways for that rule, and the check names each break.

## Limitations

The geometry is planar in decimal degrees, which holds for operating areas a few tens of kilometres across. A ring that spans more than 180 degrees of longitude is refused rather than read. The check reads airspace as the area tool returns it during the session, so a restriction issued after the draft is not seen until the next draft.

The plan release gate in `infra/policy/ot-actuation/plan_release.rego` does not yet repeat the check at release. The program proposes that the release gate run the same check against the airspace current at release, so a late restriction is caught there too.

## Result

Milestone 3 of POAM-2030-029 is done on 2030-07-17, and the item closes on Kendra Voss's verification of 2030-07-18. The SCA's AC-6 result still rests on POAM-2030-032, which stays open to 2030-09-30. ACC-2029-001 stays refused, and the agent stays at zero replicas in production. The ML Team may resubmit the acceptance to the government AO once POAM-2030-014 and POAM-2030-016 close, as ruling 6 requires.
