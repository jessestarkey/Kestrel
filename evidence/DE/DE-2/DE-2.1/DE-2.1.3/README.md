# DE-2.1.3: Authentication Events Capture

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-27, on the demo clock |
| Story | [DE-2.1](https://github.com/jessestarkey/Kestrel/issues/1126) |
| Issue | [#1129](https://github.com/jessestarkey/Kestrel/issues/1129) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board |
| Controls supported | AU-12 (partial) |

## What Was Done

Authentication events come from every identity path. Entra ID's interactive, non-interactive, service principal, and managed identity sign-in logs reach Splunk through the workspace. The domain controllers at both sites forward their Security event log, which carries Kerberos and NTLM credential validation. CyberArk sends its vault and session events to its own listener.

A new role sets the audit policy the Windows Server STIG requires on every domain controller. It records credential validation, both Kerberos services, and logons with failures as well as successes, and account lockouts. It also makes those subcategory settings override the legacy category settings, so a later policy cannot quietly turn them down. No legacy authentication path exists outside these sources.

## Artifacts

| Artifact | Kind |
|---|---|
| [The domain controller audit policy role](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/dc_audit_policy/defaults/main.yml), [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/dc-audit-policy.yml), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/dc-audit-policy-settings.yml) | Real, in this repository |
| [The Splunk source register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml), with the directory and CyberArk paths | Real, in this repository |
| [Decision CCB-2027-068](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The SCAP Compliance Checker results for the domain controllers | Notional, would exist in a live system |

## How It Was Verified

- The audit policy test confirms each sign-in subcategory records both success and failure, lockouts are recorded, and every value is one the module accepts.
- ansible-lint passes on every role and playbook, and the test runs in the Validate infrastructure workflow.
- The Splunk check confirms the directory source forwards from the domain controller inventory group, which holds both sites' controllers.
