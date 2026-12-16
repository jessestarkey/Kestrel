# ID-1.6.1: Application Consent Control (OAuth/SaaS)

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-1.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Owen Pritchard and Lena Marsh, Tier 0 administrators |
| Approved by | Configuration Control Board, through AMP version NEXT and CCB-PENDING |
| Controls supported | AC-3(12) (partial) |

## What Was Done

No user, group owner, or team owner may now consent to an application, because the tenant assigns no permission grant policy to users. A user who needs an application asks through Entra ID's admin consent workflow. The Tier 0 identity administrators review each request against the application's intake, and a request no one decides expires after 14 days.

The tenant's default application management policy stops any application from adding a password. Application passwords and certificates last at most 180 and 365 days. These settings close five SCuBA Entra ID policies that had waited on this outcome. Splunk raises a finding for every consent, which the Security Team confirms against intake.

## Artifacts

| Artifact | Kind |
|---|---|
| [The tenant baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/tenant-baseline.yaml) | Real, in this repository |
| [The consent and application credential settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/tenant.tf) | Real, in this repository |
| [The Tier 0 detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/identity-tier0.yaml) | Real, in this repository |
| [AMP version NEXT](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#12-third-party-and-vendor-access), Section 12 | Real, in this repository |
| The applied tenant settings and the first consent requests | Notional, would exist in a live system |

## How It Was Verified

- [The identity threat check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_identity_threat.py) fails if any user may consent, the reviewers are not an administrative group, requests never expire, or applications may add a password. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_identity_threat.py) breaks each rule.
- The Entra root's OpenTofu tests confirm the consent, workflow, and credential settings.
- Both run in the Validate infrastructure workflow.
