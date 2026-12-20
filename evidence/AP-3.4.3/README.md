# AP-3.4.3: Rate Limiting and Injection Testing

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-3.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Mission Team 1 and Mission Team 2, on Platform Team tooling (Priya Raman, ISSO) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-10 (partial), SI-10(6) (partial) |

## What Was Done

The test job sends ten calls past each API's per-identity limit, directly to the service in stage and never through the WAF. Calls under the limit must be served, and the throttled answer must leak no stack trace or version.

SQL, command, template, and deserialization payloads go into every path parameter. A server error, an error signature, or an answer delayed as long as the payload asks fails the case.

## Artifacts

| Artifact | Kind |
|---|---|
| [The API test register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/api-tests.yaml) | Real, in this repository |
| [The test job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/api_tests.py) | Real, in this repository |
| [The script test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_app_testing_scripts.py) | Real, in this repository |

## How It Was Verified

- The testing check confirms each entry declares a per-identity limit.
- The script test confirms a throttled answer that leaks a stack frame fails, throttling below the limit fails, a slow answer to a timing payload fails, and a quick refusal passes.
