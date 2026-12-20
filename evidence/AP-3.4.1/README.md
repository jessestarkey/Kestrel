# AP-3.4.1: API Schema/Contract Security Testing

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-3.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Mission Team 1 and Mission Team 2, on Platform Team tooling (Priya Raman, ISSO) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-11(6) (partial) |

## What Was Done

Every first-party API in the runtime API inventory has an entry in the API test register, or a reason with its task. The register reads each API's routes from the inventory rather than keeping a second list.

GitLab API Fuzzing runs each entry's profile against the schema intake recorded. The test job calls each undeclared method on a declared path, and each retired version, and expects 404, 405, or 410. A GraphQL API adds introspection, depth, batching, and field authorization cases, and a gRPC API adds a reflection case. Today the analyst assistant's and the planning agent's APIs run, and the partner API and cloud detection wait on PLAT-1241 and PLAT-1242.

## Artifacts

| Artifact | Kind |
|---|---|
| [The API test register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/api-tests.yaml) | Real, in this repository |
| [The API security template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/api-security.gitlab-ci.yml) | Real, in this repository |
| [The test job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/api_tests.py) and [the fuzzing profile script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/api_profile.py) | Real, in this repository |
| [The runtime API inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/apis.yaml) | Real, in this repository |
| The [ASP](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 5, API security testing | Real, in this repository |
| PLAT-1241 and PLAT-1242 | Notional |

## How It Was Verified

- The testing check confirms every first-party API has an entry or a reason, each in stage with a fuzzing profile GitLab offers.
- Its test rejects a first-party API with no entry, a target through the edge, and a GraphQL API with no introspection case.
- The script test confirms the retired version is probed and that a GraphQL API gets every schema case, failing one that answers introspection.
