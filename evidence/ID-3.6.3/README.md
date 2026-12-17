# ID-3.6.3: Developer Workflow for Secrets

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-3.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-5(7) (partial) |

## What Was Done

Developers never handle production secrets, since no person holds a role that reads a vault secret. Workloads read their secrets through their own identity, from mounted files.

Every repository starts from an ignore baseline that keeps credential files out, and a Gitleaks pre-commit hook stops a secret before it is committed. Push protection on the server is the backstop.

AMP Section 9 now states the workflow. It previously said developers fetch secrets from the dev/test vaults with their own identity, which the role separation policy forbids.

Items to confirm on a live system:
- Each project's push protection is on, owned by the Platform Team, by 2028-09-30.

## Artifacts

| Artifact | Kind |
|---|---|
| [The ignore baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/secret-detection/gitignore-baseline) | Real, in this repository |
| [The developer secrets check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_developer_secrets.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_developer_secrets.py) | Real, in this repository |
| [AMP, Section 9](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan) | Real, in this repository |
| Each developer's installed hook | Notional, would exist in a live system |

## How It Was Verified

- The developer secrets check passes, and its test rejects literal secrets in a manifest and missing ignore patterns, and accepts a mounted secret file.
