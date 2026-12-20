# AP-3.2.3: Authenticated Scan Configuration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-3.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with each mission team (Priya Raman, ISSO) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-11(8) (partial) |

## What Was Done

Each DAST target is scanned unauthenticated and once for every role the identity model grants on it. Each role has its own scan identity, an Entra app registration whose federated credential trusts only the pipeline's GitLab ID token, so no scan identity holds a password.

The job exchanges that token for a stage access token, sends it only to the target's host, and passes it in a report no user can download that expires in an hour. A coverage check fails a scan that never reached its role's canary page, or that reached a sign-in path. The service desk customer profile waits on PLAT-1240.

## Artifacts

| Artifact | Kind |
|---|---|
| [The DAST register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/dast.yaml) | Real, in this repository |
| [The token exchange](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/stage_token.py) | Real, in this repository |
| [The coverage check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/dast_coverage.py) | Real, in this repository |
| [The pipeline credentials register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/credentials.yaml) | Real, in this repository |
| [The script test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_app_testing_scripts.py) | Real, in this repository |
| The scan identities' app registrations and federated credentials in Entra ID | Notional |
| PLAT-1240 | Notional |

## How It Was Verified

- The testing check confirms every granted role, and every entitlement bundle the assistant reads, has a profile with its scan identity, client ID, and canary.
- Its test rejects a granted role with no profile, a profile for a role nobody holds, a profile with no canary, and a token report users can download.
- The script test confirms a scan that lost its session or landed on sign-in fails, and that a path that only looks like the canary does not count.
- The credentials check confirms the stage ID token and the exchanged token are registered and used only where registered.
