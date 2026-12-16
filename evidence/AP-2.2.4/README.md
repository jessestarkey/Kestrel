# AP-2.2.4: Error Handling and Message Disclosure

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-27, on the demo clock |
| Story | [AP-2.2](https://github.com/jessestarkey/Kestrel/issues/508) |
| Issue | [#512](https://github.com/jessestarkey/Kestrel/issues/512) |
| Performed by | PMO ISSE, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-096](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-11 (full) |

## What Was Done

The coding standard now carries six error handling rules, each naming how it is checked:
1. A user sees a generic message and a correlation ID, never a stack trace, exception text, query fragment, file path, or internal host name.
2. Sign-in and account recovery answer the same way, in the same time, whether or not the account exists.
3. Each request runs under a handler at the service boundary that catches every error.
4. The detail goes to Splunk under the correlation ID through Application/API Logging (DE-2.4), where only the owning team and the Security Team read it.
5. An error denies the request, and never falls back to allowing it.
6. Debug modes, profilers, and verbose error pages are off in every release build.

Three Semgrep-syntax rules find the patterns a tool can see. They catch a Go handler writing an error's text to the response, a Flask or FastAPI application in debug mode, and an Express handler sending a stack trace. The rest are checked by the security tests in ASP Section 2, such as the malformed input test and the logging test, and by code review. The runtime baseline's RB-17 checks the release in stage for debug features.

No application team has started building, so no code has been checked against the rules yet.

Items to confirm on a live system:
- The first application's Section 2 tests showing the generic response and the matching Splunk event.

## Artifacts

| Artifact | Kind |
|---|---|
| [The error handling rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/coding-standard/standard.yaml) in the coding standard | Real, in this repository |
| [The three Semgrep-syntax rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/semgrep/coding-standard.yml), with test files | Real, in this repository |
| [The ASP](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 3 | Real, in this repository |
| The first application's test results | Notional |

## How It Was Verified

- `semgrep --test` passes for the three error handling rules, which flag `http.Error(w, err.Error(), ...)`, `app.run(debug=True)`, and `res.status(500).send(err.stack)` and pass their generic counterparts.
- `python infra/policy/coding-standard/check.py` confirms every rule names how it is verified, and its test rejects one that names nothing.
