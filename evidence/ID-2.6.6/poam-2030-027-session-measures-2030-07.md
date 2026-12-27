# ID-2.6.6 July 2030 Record: The Session Measure Chosen for Each Application

> **Notional system.** KESTREL is fictional. This record shows what a design decision on session binding holds. The product statements are notional.

| Field | Value |
|---|---|
| Answers | POAM-2030-027, milestone 1, due 2030-07-31 |
| Decided | 2030-07-29, on the demo clock |
| Decided by | Jordan Ellery, PMO ISSE, with Owen Pritchard, Platform Team lead, and the Security Team for Splunk |
| Reported to | Marcus Oyelaran, ISSM |
| Procedure | [Account Management Plan, Section 7](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan) |

## The Weakness

A session cookie from any of the six applications replays from another host for up to eight hours, as TPF-2030-001 showed. Tern Point's July test copied seven such cookies again from a VDI session.

## The Measures

Each application was read against what its current release offers. Where a product cannot bind its session to the device, the measure shortens the session and asks for a fresh sign-in before a sensitive action.

| Application | Can it bind the session | Measure chosen |
|---|---|---|
| Pomerium | Yes, through its device identity policy | Bind every route to the managed device's credential |
| GitLab | No | Require a fresh sign-in to approve a merge request, and shorten the idle session to 15 minutes |
| Jira | No | Shorten the session to one hour with a 15-minute idle limit |
| Artifactory | No | Shorten the interface session to one hour, and keep automation on scoped tokens |
| Dependency-Track | No | Shorten its token lifetime to one hour |
| Splunk | No | Shorten the session to one hour with a 15-minute idle limit |

The shorter sessions need an AMP Section 7 change, which goes to the board with milestone 2. The program rejected keeping eight-hour sessions with a risk acceptance for all six, since five have a measure available now.

## Result

Every application has a chosen measure, so milestone 1 is met on 2030-07-29. Milestone 2 applies each measure by 2030-09-30, and the tester who found TPF-2030-001 then retries the replay.
