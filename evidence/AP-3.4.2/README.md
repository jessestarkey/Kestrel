# AP-3.4.2: Authentication/Authorization Abuse Testing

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

The test job calls every declared route without a token and as each identity the API denies. Every route that names an object is also called as an identity that does not own it, using a stage fixture.

Test identities sign in the same way scan identities do, through the pipeline's GitLab ID token, so none holds a secret. A served request that should have been refused fails the job and is triaged under the DAST findings rules.

## Artifacts

| Artifact | Kind |
|---|---|
| [The API test register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/api-tests.yaml) | Real, in this repository |
| [The test job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/api_tests.py) | Real, in this repository |
| [The testing check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_app_testing.py) | Real, in this repository |
| The test identities' app registrations in Entra ID | Notional |

## How It Was Verified

- The testing check confirms each entry has an allowed and a denied identity, and every object route has an object case made by an identity that does not own the object.
- Its test rejects an object route with no case and an object case made by its owner.
- The script test runs every case against a fake service that serves everything, and every kind fails.
