# AP-4.6.3: Security-Relevant Feature Flag Change Control

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-4.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-5 (partial), CM-5(1) (partial) |

## What Was Done

The feature flag rules class a flag as security relevant when it switches authorization, validation, cryptography, logging, rate limits, diagnostics, or authentication. Such a flag ships as release configuration, so changing it takes the same review and signed release as the code it switches.

GitLab lets any Developer change a runtime flag, so runtime flags may switch only behavior that is not security relevant. Each project declares its flags in a file the Security Team reviews as a code owner. The release gate's flag check refuses a security-relevant runtime flag, or any flag past its retirement date. Splunk reports every runtime flag change from GitLab's audit stream.

## Artifacts

| Artifact | Kind |
|---|---|
| [The feature flag rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/feature-flags.yaml) | Real, in this repository |
| [The flag check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/feature_flags.py) | Real, in this repository |
| [The release gate template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/release-gate.gitlab-ci.yml) and [release risk model](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/release-risk/model.yaml) | Real, in this repository |
| [The code owner rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/CODEOWNERS) | Real, in this repository |
| [The flag change detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/pipeline-governance.yaml) | Real, in this repository |
| The [ASP](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 5, feature flags | Real, in this repository |
| Each project's flag file | Notional |

## How It Was Verified

- The delivery check confirms the categories cover every behavior the design names, a flag lives at most 180 days, the gate runs the flag check, and the Security Team owns every flag file.
- Its test rejects a security flag served at run time, a flag past retirement, and a flag meant to live a year.
- The release risk check confirms the flag check is a gate job the template needs.
