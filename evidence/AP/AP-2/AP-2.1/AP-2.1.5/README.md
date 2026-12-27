# AP-2.1.5: AI Coding Agent Credential Provisioning

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [AP-2.1](https://github.com/jessestarkey/Kestrel/issues/504) |
| Issue | [#1623](https://github.com/jessestarkey/Kestrel/issues/1623) |
| Performed by | Owen Pritchard, Tier 0 administrator, with Lena Marsh, Tier 0 administrator |
| Approved by | [CCB-2027-165](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-5(6) (partial) |

## What Was Done

The coding agent's credential register records each credential the service holds, with its issuer, scope, lifetime, holder, and revocation. GitLab issues a two-hour token for one developer after sign-in, limited to reading and writing repositories. The service holds it in memory and revokes it when the session ends, at once on exposure, and at offboarding. The service reaches the model through the AI gateway under its own workload identity, so no model key exists. The sandbox holds no credential, and the sandbox policy denies every credential store.

Secret scanning gained a rule for a literal model or tool key in an agent's settings, at the pre-commit hook and in every pipeline.

## Artifacts

| Artifact | Kind |
|---|---|
| [The coding agent configuration](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/config.toml) | Real, in this repository |
| [ASP Section 3, Coding agent guardrails and credentials](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#3-secure-coding-and-dependency-standards) | Real, in this repository |
| [The coding agent credential register](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/credentials.yaml) | Real, in this repository |
| [The secret scanning rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/secret-detection/gitleaks.toml) | Real, in this repository |

## How It Was Verified

- [The coding agent check](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/check.py) fails a credential that lives over two hours, carries the GitLab API scope, lacks a revocation path, or names a principal the AI gateway does not admit. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/test_check.py) breaks each rule.
- [The secret scanning check](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/check_secret_detection.py) confirms the new rule finds its sample and passes a variable reference, at commit and in the pipeline.
