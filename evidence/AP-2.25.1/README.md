# AP-2.25.1: Short-Lived/Ephemeral CI Credential Issuance

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-01, on the demo clock |
| Story | [AP-2.25](https://github.com/jessestarkey/Kestrel/issues/591) |
| Issue | [#592](https://github.com/jessestarkey/Kestrel/issues/592) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-091](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-5(6) (partial) |

## What Was Done

Every credential a pipeline job uses is now listed in one register, with how the job obtains it. Most never exist outside the job. The runner's workload identity signs in to Azure with a projected service account token. GitLab issues an ID token for each service a job calls, scoped by its audience to Artifactory or Dependency-Track, and the token expires with the job. The GitLab job token covers calls back to GitLab. Dependency-Track's access token is exchanged from the ID token inside the job.

A check reads every pipeline template and each script a template runs. It fails on a credential-like variable the register does not list, an ID token with the wrong audience, or a literal secret in a template's variables. It also fails when an exchanged token names no source token, or a federated credential is used by a runner without a workload identity.

Items to confirm on a live system:
- The Entra access token lifetime the runners receive, which Microsoft documents as up to 24 hours and the register marks to confirm.
- That Artifactory and Dependency-Track accept the ID tokens with the registered audiences, and refuse one issued for the other.

## Artifacts

| Artifact | Kind |
|---|---|
| [The credential register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/credentials.yaml) | Real, in this repository |
| [The credential check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_credentials.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_credentials.py) | Real, in this repository |
| [The ASP, version 1.11](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 3 | Real, in this repository |
| The first pipeline run that signs in through each mechanism | Notional |

## How It Was Verified

- `python infra/pipeline/check_credentials.py` passes on the register and the templates.
- `python infra/pipeline/test_check_credentials.py` rejects 11 broken copies, among them an unregistered token, a wrong audience, and a literal secret.
