> **Notional system.** KESTREL is fictional. This page stands in for the exception register in KESTREL's self-hosted Jira Service Management. The exceptions it lists are notional.

# Policy Exception Register

This page lists every exception to a KESTREL policy, standard, or procedure, wherever it is held. An exception a gate or scan reads stays in that tool's own register, beside the rule it relaxes. Every other exception is held in the policy register. The [Governance Program Charter](Governance-Program-Charter), Section 5, sets how an exception is requested, approved, and ended.

**NIST Control Mapping:** None. The SABER leaves Policy Exception Management unmapped.

*Traces to GV-2.2.1, GV-2.2.2, and GV-2.2.3.*

**How it is kept.** This page is generated from [`register.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/exceptions/register.yaml) and the registers it indexes. A [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/exceptions/check.py) in the Validate infrastructure workflow fails when an exception passes its end date, runs longer than 1 year from its approval, or lacks its owner, approver, or compensating measures. It reports each exception that ends within 30 days, so the owner can remediate, re-justify, or escalate it in time. It also fails when an exception-shaped list appears anywhere in the repository outside this index.

---

## Requesting an Exception

Every exception starts as a Policy Exception request in the KESTREL Service Desk. It records these fields: Requirement, Reason, Scope, Compensating measures, End date, Owner, Team the requirement blocks. A request missing its requirement or its end date is refused. The ISSM scores the risk, and approval follows Risk Acceptance Process (`RK-1.4`) through an acceptance of source kind Policy exception.

---

## Current Exceptions

Every exception in force, from every register. An exception that is recorded but not active, such as one waiting on the AO, is listed under its register below.

| Register | Exception | Owner | Approved by | Approved | Ends | Renewals |
|---|---|---|---|---|---|---|
| Hardening waivers | HW-001 | Platform Team | CCB-2027-199 | 2030-03-05 | 2031-02-28 | 0 |

---

## Trends

The ISSM reports the exception population to the steering committee every 3 months, from 2029-06-30, and the report feeds the Security Program Metrics/Posture Dashboard for Leadership Reporting. The report groups exceptions by the requirement they depart from, not by who asked, since repeated exceptions to one requirement point at the requirement. A requirement or control family holding 3 exceptions, or an exception renewed 3 times, is a design signal the committee sends to the requirement's owner. The groupings below cover the exceptions in force, and [`trends.py`](https://github.com/jessestarkey/Kestrel/blob/main/tools/exceptions/trends.py) adds each one's age and renewal count for the quarter's report.

| Requirement | Exceptions | Most renewals | Earliest approved |
|---|---|---|---|
| AP-2.16, Hardening waivers | 1 | 0 | 2030-03-05 |

| Control family | Exceptions | Most renewals | Earliest approved |
|---|---|---|---|
| CM | 1 | 0 | 2030-03-05 |

| Owner | Exceptions | Most renewals | Earliest approved |
|---|---|---|---|
| Platform Team | 1 | 0 | 2030-03-05 |

**Design signals in force:** None.

**Reports filed:**

| Quarter | Date | Delivered to | Active | Recorded | Signals |
|---|---|---|---|---|---|
| 2029-Q2 | 2029-06-26 | Steering committee | 1 | 2 | None |
| 2029-Q3 | 2029-09-25 | Steering committee | 1 | 2 | None |
| 2029-Q4 | 2029-12-20 | Steering committee | 0 | 2 | None |
| 2030-Q1 | 2030-03-18 | Steering committee | 1 | 2 | None |
| 2030-Q2 | 2030-06-16 | Steering committee | 1 | 2 | None |

---

## Registers

Each tool register stays where its tool reads it. The outcome named beside it sets its own rules, and this page holds it to the common ones too.

| Register | Outcome | File | Active | Inactive | Own term limit |
|---|---|---|---|---|---|
| Branch protection exceptions | AP-4.1 | [`infra/gitlab/branch-protection.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/branch-protection.yaml) | 0 | 0 | 90 days |
| Hardening waivers | AP-2.16 | [`infra/policy/hardening/waivers.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/hardening/waivers.yaml) | 1 | 0 | None |
| Runtime protection policy deviations | AP-5.9 | [`infra/kubernetes/contrast/protect-policy.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/contrast/protect-policy.yaml) | 0 | 0 | None |
| Accepted container image vulnerabilities | AP-2.5 | [`infra/policy/vulnerability-exceptions.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/vulnerability-exceptions.yaml) | 0 | 0 | None |
| Admission control exemptions | AP-2.19 | [`infra/policy/exemptions.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/exemptions.yaml) | 0 | 0 | None |
| Release threshold overrides | AP-4.5 | [`infra/policy/release-risk/overrides.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/release-risk/overrides.yaml) | 0 | 0 | None |
| Remediation deadline exceptions | DI-4.8 | [`infra/vpmp/exceptions.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/vpmp/exceptions.yaml) | 0 | 0 | None |
| Retained insecure protocols | NE-1.3 | [`infra/network/insecure-protocols.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/insecure-protocols.yaml) | 0 | 0 | None |
| File transfer exception | DA-2.3 | [`infra/transfer/paths.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/transfer/paths.yaml) | 0 | 1 | None |
| Hardware sourcing exceptions | GV-3.4 | [`tools/provenance/sources.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/provenance/sources.yaml) | 0 | 0 | None |
| DLP rule exceptions | DA-1.5 | [`infra/dlp/rules.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/dlp/rules.yaml) | 0 | 0 | 30 days |
| Threat prevention promotion extensions | NE-3.2 | [`infra/network/threat-prevention.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/threat-prevention.yaml) | 0 | 0 | None |
| Training platform rule deviations | AI-4.8 | [`infra/pipeline/training.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/training.yaml) | 0 | 0 | 180 days |
| Policy exceptions | GV-2.2 | [`tools/exceptions/register.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/exceptions/register.yaml) | 0 | 0 | None |

---

## Not Exceptions

These lists look like exception registers but hold something else, so the common rules do not apply to them.

| File | Key | Why it is not an exception |
|---|---|---|
| `infra/policy/exemptions.yaml` | `exemptions` | Azure Policy exemptions the board approved as permanent design, each with conditions the plan rules enforce |
| `infra/ansible/roles/stig_rhel9/defaults/main.yml` | `stig_rhel9_common_deviations` | Board-approved STIG tailoring |
| `infra/ansible/roles/stig_rhel9/defaults/main.yml` | `stig_rhel9_deviations` | Board-approved STIG tailoring for one image |
| `infra/ansible/roles/stig_windows/defaults/main.yml` | `stig_windows_deviations` | Board-approved STIG tailoring for one image |
| `infra/ansible/image-rhel9.yml` | `[].roles[].vars.stig_rhel9_deviations` | The image's use of the STIG tailoring above |
| `infra/network/device-baselines.yaml` | `classes[].deviations` | Board-approved tailoring of each network device class's baseline |
| `infra/identity/maintenance-windows.yaml` | `extension` | The rules for extending a fleet maintenance window past its schedule, ID-4.5.5, not an exception to any control |
| `infra/network/access-point.yaml` | `management.exceptions` | Rules the design permits outside the management path, each a pipeline or scanner identity with no interactive session |
| `tools/authorization/ato.yaml` | `rhel_deviations` | The AO's rulings on four RHEL 9 deviations in ATO-2030. Condition A16 enters each one in the risk acceptances with the ISSM's score |
| `infra/network/remote-access.yaml` | `split_tunneling.exceptions` | The design rule for split tunneling, empty because no tunnel is offered |
| `infra/splunk/network.yaml` | `exceptions` | Segments the silent-segment detection does not expect traffic from, a detection setting rather than a departure from a requirement |
| `infra/identity/roles.yaml` | `security_exceptions` | Named write roles in the role design, held to the role catalog's rules |
| `infra/policy/iac/baseline.yaml` | `disabled_rules` | Scanner tuning, reviewed each quarter under the IaC scanning baseline |
| `infra/policy/iac/baseline.yaml` | `file_suppressions` | Scanner tuning, reviewed each quarter under the IaC scanning baseline |
| `infra/artifactory/repositories.yaml` | `curation.waivers` | Who may approve a quarantine window waiver and for how long, a setting rather than a register. Each waiver is held in JFrog Curation, which ends it on its own date |
| `infra/policy/iac/baseline.yaml` | `dismissed` | False positives, reviewed each quarter under the IaC scanning baseline |
| `infra/policy/sast/baseline.yaml` | `disabled_rules` | Scanner tuning, reviewed under the SAST false-positive baseline |
| `infra/pipeline/training.yaml` | `sast.tuning.disabled_rules` | Scanner tuning for the training rules, reviewed each quarter, and never a strict rule |
| `infra/gitlab/secret-detection/settings.yaml` | `push_protection.overrides` | Who may adjudicate a skipped push, not a standing permission |
| `infra/policy/dependencies/criteria.yaml` | `licenses.accepted` | The licenses the standard allows |
| `tools/risk/acceptances.yaml` | `acceptances[].extensions` | Risk acceptance extensions, held to the Risk Acceptance Process by its own check |
| `tools/risk/ranking.yaml` | `deviations` | Times the weekly remediation forum worked an item out of the ranking's order, a record of how work was sequenced rather than a departure from a requirement |
| `infra/kubernetes/admission/policies/constraints/*` | `spec.parameters.exemptions` | The admission register's entries, mirrored into each constraint and compared by the admission check |
| `infra/kubernetes/admission/policies/templates/*` | `spec.crd.spec.validation.openAPIV3Schema.properties.exemptions` | The schema of the mirrored entries |
