# ID-1.4.1: Identity Platform Protection Tool Deployment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-17, on the demo clock |
| Story | [ID-1.4](https://github.com/jessestarkey/Kestrel/issues/21) |
| Issue | [#22](https://github.com/jessestarkey/Kestrel/issues/22) |
| Performed by | Owen Pritchard and Lena Marsh, Tier 0 administrators |
| Approved by | Configuration Control Board, through AMP version 1.9 |
| Controls supported | SI-4(2) (partial) |

## What Was Done

Defender for Identity now watches every domain controller, in the data center and at the alternate site. Its sensor runs on top of Defender for Endpoint, which every domain controller already carries, so the sensor adds no new firewall rule. An Ansible playbook sets the audit policy, NTLM auditing, and domain object auditing that the sensor reads.

Entra ID Protection rates cloud users and sign-ins. Four new Conditional Access policies act on those ratings: a high-risk user or sign-in is blocked, a medium-risk sign-in must present the certificate again, and device code sign-in is blocked. The two break-glass accounts are excluded, as they are from every policy.

Splunk pulls Defender for Identity and Entra ID Protection alerts through the Graph security alerts API, alongside Defender for Cloud. Three detections route to the Security Team: an alert on a domain controller, a user rated high risk, and a privileged role assignment change.

## Artifacts

| Artifact | Kind |
|---|---|
| [The risk policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/authentication.yaml) and [their Conditional Access build](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/authentication.tf) | Real, in this repository |
| [The Defender for Identity playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/configure-defender-identity.yml) and [its role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/defender_identity) | Real, in this repository |
| [The identity threat detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/identity-threat.yaml) | Real, in this repository |
| [AMP version 1.9](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#7-session-and-risk-based-access), Section 7 | Real, in this repository |
| The sensors on the domain controllers, the policies in the tenant, and the first alerts in Splunk | Notional, would exist in a live system |

## How It Was Verified

- [The identity threat check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_identity_threat.py) fails if the risk policy stops blocking high risk, reauthenticating medium risk, or blocking device code. It also fails if a detection or the alert source goes missing, or a domain controller misses either playbook. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_identity_threat.py) breaks each rule.
- The Entra root's OpenTofu tests confirm each risk policy's conditions and grant.
- A playbook test confirms the NTLM and audit settings the sensor needs.
- All three run in the Validate infrastructure workflow. The detections' field names are confirmed against the first live alerts.
