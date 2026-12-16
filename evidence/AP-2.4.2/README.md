# AP-2.4.2: Historical Repository Scan and Remediation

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

KESTREL's own repository, which stands in for its GitLab projects, was swept across its full history with Gitleaks v8.24.2 and its default rules. The sweep covered 262 commits and found 13 matches. The Security Team adjudicated every one a false positive: two made-up GitLab tokens in tests, five published Azure role IDs, a placeholder key version, and five component names in generated prose.

No match was a live credential, so nothing needed rotating. Each false positive's exact value went into the allowlist the hook and the pipeline share. A rescan of the same history with the program rules found nothing.

From now on, a scheduled policy scans each project's full history every Sunday. A repository is also swept in full when it is onboarded, after a force push, and when the rules change. A secret found in history is rotated first, revoked second, and removed from history last.

## Artifacts

| Artifact | Kind |
|---|---|
| [The secret scanning settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/secret-detection/settings.yaml), with the sweep record | Real, in this repository |
| [The shared rules and allowlist](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/secret-detection/gitleaks.toml) | Real, in this repository |
| [The security policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/security-policies/policy.yml), with the secret detection scan execution and approval policies | Real, in this repository |
| [ASP Section 3](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#3-secure-coding-and-dependency-standards) | Real, in this repository |
| The weekly scans' findings in GitLab's vulnerability report | Notional, would exist in a live system |

## How It Was Verified

- [The secret scanning check](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/check_secret_detection.py) fails if a sweep finding has no verdict, if a real one was not rotated before removal, if a sweep was not rescanned clean, or if the weekly scan stops covering full history.
- [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/test_check_secret_detection.py) proves the check rejects 19 broken copies of the settings and the policies, each for its own reason.
- The sweep and rescan were run with the gitleaks container over a clone of this repository at commit f0de4273.
