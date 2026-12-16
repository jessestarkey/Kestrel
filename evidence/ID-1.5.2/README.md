# ID-1.5.2: Certificate Authority Infrastructure Hardening

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-1.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Owen Pritchard and Lena Marsh, Tier 0 administrators, with the Tier 0 Key Custodians |
| Approved by | Configuration Control Board, through AMP version NEXT and CCB-PENDING |
| Controls supported | CM-6 (partial) |

## What Was Done

The root authority stays offline, with its key in the nShield HSMs. The issuing authorities no longer accept a subject alternative name that a request adds, and they refuse unencrypted requests. Web enrollment and the enrollment web services are removed, and no account is an enrollment agent. Only the Tier 0 Key Custodians manage an authority, and only the PKI Officers approve certificates.

Each certificate template now carries its enrollment permissions and subject source from the register. A template whose requester supplies the subject is enrolled only by the Keyfactor Command service account, or by a Tier 0 Key Custodian with a certificate manager's approval. That closes a path in the workload TLS template, which had allowed any enrolling account to name a server and use the certificate for client authentication. No broad group enrolls in such a template, owns a template, or manages an authority.

Splunk alerts when an authority issues a certificate carrying a requester-supplied name.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Tier 0 register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/tier0.yaml) | Real, in this repository |
| [The authority role](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/adcs_authority/tasks/main.yml) | Real, in this repository |
| [The template role](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/adcs_templates/tasks/main.yml) | Real, in this repository |
| [The Tier 0 detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/identity-tier0.yaml) | Real, in this repository |
| [AMP version NEXT](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#10-privileged-access-management), Section 10 | Real, in this repository |
| The roles run against both issuing authorities, and the template permissions they leave | Notional, would exist in a live system |

## How It Was Verified

- [The Tier 0 check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_tier0.py) fails if the SAN flag stays, web enrollment stays, an enrollment agent exists, or a broad group manages an authority. It also fails if a requester-supplied template is enrolled by anyone but the issuance service without approval. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_tier0.py) breaks each rule.
- The Ansible tests `adcs-authority-settings.yml` and `adcs-templates-render.yml` confirm the roles carry the register's flags, features, and enrollment rights.
- Both run in the Validate infrastructure workflow.
