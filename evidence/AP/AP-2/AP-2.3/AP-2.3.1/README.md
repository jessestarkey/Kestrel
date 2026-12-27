# AP-2.3.1: SAST Tool Integration Into CI Pipeline

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-16, on the demo clock |
| Story | [AP-2.3](https://github.com/jessestarkey/Kestrel/issues/513) |
| Issue | [#514](https://github.com/jessestarkey/Kestrel/issues/514) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | SA-11(1) (partial), SA-15(7) (partial) |

## What Was Done

Every project includes the SAST template, so GitLab SAST runs on every commit and merge request. Its Semgrep-based analyzers cover Go, Python, TypeScript, Java, and C and C++. GitLab Advanced SAST runs beside them and is the only GitLab analyzer that covers Rust, where its support is still beta.

The analyzer images come through Artifactory's GitLab remote, under its security-products namespace. Findings appear in the merge request and the pipeline's security tab, where the developer already looks.

## Artifacts

| Artifact | Kind |
|---|---|
| [The SAST template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/sast.gitlab-ci.yml) | Real, in this repository |
| [The false-positive baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/sast/baseline.yaml) and [the program ruleset](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/sast-ruleset.toml) | Real, in this repository |
| [Decision CCB-2027-042](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| A merge request showing its SAST findings | Notional, would exist in a live system |

## How It Was Verified

- The [SAST check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/sast/check.py) confirms every approved language has a named analyzer and the template runs both analyzers through Artifactory. It also confirms each disabled rule has a baseline entry and each entry a disabled rule, and that the policy blocks new Critical and High findings until the PMO ISSE approves. A test proves it rejects seven broken settings, such as a dismissal getting around the policy.
