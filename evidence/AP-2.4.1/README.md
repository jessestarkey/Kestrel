# AP-2.4.1: Secret Scanning Tool Integration Into CI Pipeline

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-2.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Security Team (Kendra Voss, ISSO) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-5(7) (partial) |

## What Was Done

GitLab pipeline secret detection now runs in every pipeline on every branch of every project in the KESTREL group. A scan execution policy injects it, so no project can remove it, and its analyzer comes from Artifactory's mirror.

Each scan reads KESTREL's ruleset from the pipeline templates project at a release tag. The ruleset extends GitLab's packaged rules with four program formats that no vendor rule finds: literal directory bind passwords, literal OpenTofu state passphrases, Splunk collector tokens, and Atlassian personal access tokens.

A merge request approval policy holds any new secret finding, of any severity and even when dismissed, until the Security Team approves it as a false positive. A real secret is rotated under the AMP, not approved.

## Artifacts

| Artifact | Kind |
|---|---|
| [The pipeline ruleset](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/secret-detection/secret-detection-ruleset.toml) | Real, in this repository |
| [The security policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/security-policies/policy.yml), with the secret detection scan execution and approval policies | Real, in this repository |
| [The secret scanning settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/secret-detection/settings.yaml) | Real, in this repository |
| [ASP Section 3](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#3-secure-coding-and-dependency-standards) | Real, in this repository |

## How It Was Verified

- [The secret scanning check](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/check_secret_detection.py) fails if secret detection stops running in every pipeline, if the ruleset is read from anything but a templates release, or if a dismissed or lower-severity secret could merge without the Security Team. It also fails if the pipeline ruleset and the hook's rules differ.
- [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/test_check_secret_detection.py) proves the check rejects 19 broken copies of the settings and the policies, each for its own reason.
- Gitleaks v8.24.2 ran the program rules against sample files with each format and found every secret, while passing each variable reference and placeholder.
- GitLab's pipeline secret detection, scan execution policy, and merge request approval policy documentation was read for the ruleset passthrough, the remote ruleset variable, and the secret_detection scanner value.
