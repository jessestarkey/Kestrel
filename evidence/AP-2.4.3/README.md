# AP-2.4.3: Pre-Commit Hook Enforcement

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

Every program repository now carries a Gitleaks pre-commit hook and its rules. The hook scans only the staged change and refuses the commit on a match, with the matched value redacted. It runs the gitleaks binary already installed on the laptop, from Artifactory's mirror, so pre-commit fetches nothing from outside the boundary.

The performer installs the hook on every laptop used for KESTREL work under the interconnection agreement. A developer can skip it, so it saves a rotation rather than enforcing anything, and push protection is the enforcing control. Both files are code-owned, so a project cannot loosen its rules without the Platform Team and the Security Team.

AMP Section 9 named the wrong tool for the hook, GitLab secret detection, and now names Gitleaks.

## Artifacts

| Artifact | Kind |
|---|---|
| [The pre-commit configuration](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/secret-detection/pre-commit-config.yaml) and [rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/secret-detection/gitleaks.toml) | Real, in this repository |
| [CODEOWNERS](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/CODEOWNERS), with both files in each section | Real, in this repository |
| [ASP Section 3](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#3-secure-coding-and-dependency-standards) | Real, in this repository |
| The hook installed on each performer laptop | Notional, would exist in a live system |

## How It Was Verified

- [The secret scanning check](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/check_secret_detection.py) fails if the hook stops scanning the staged change with the program rules, fetches its tool, or drops the pinned version, or if either file leaves CODEOWNERS.
- [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/test_check_secret_detection.py) proves the check rejects 19 broken copies of the settings and the policies, each for its own reason.
- The hook's command was taken from Gitleaks' own pre-commit hook definition, and the rules were confirmed to load in Gitleaks v8.24.2.
