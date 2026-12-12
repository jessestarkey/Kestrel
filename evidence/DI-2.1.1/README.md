# DI-2.1.1: Secure-By-Default Provisioning

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-09, on the demo clock |
| Story | [DI-2.1](https://github.com/jessestarkey/Kestrel/issues/201) |
| Issue | [#202](https://github.com/jessestarkey/Kestrel/issues/202) |
| Performed by | Platform Team, with the Tier 0 administrators |
| Approved by | Configuration Control Board |
| Controls supported | CM-6(1) (partial) |

## What Was Done

Every Azure resource is now created from code by one of two recorded paths. The landing zone pipeline plans and applies seven OpenTofu roots on the protected main branch, from a protected runner. Its identity holds Contributor at the management group, and may grant only three data-plane roles under a role assignment condition. The management group, the hub, the spokes, the evidence repository, and Entra ID grant privileged access or set policy. A Tier 0 administrator applies them from a privileged access workstation, with the same commands and gate.

CMP version 0.18 lists the secure defaults the landing zone modules set, with the pipeline rule and the Azure Policy definition that enforce each. The CMP had claimed that Azure Policy denies portal creation, which it cannot do. A Splunk detection now flags every change a person makes in Azure, and the owning team adds it to code or reverses it within five business days. The build image now carries OpenTofu.

## Artifacts

| Artifact | Kind |
|---|---|
| [The deploy register](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/deploy.yaml) | Real, in this repository |
| [The landing zone pipeline template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/landing-zone.gitlab-ci.yml) | Real, in this repository |
| [The runner's grants in the management root](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/management/pipeline.tf) | Real, in this repository |
| [The detection for changes made outside code](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/cloud-change.yaml) | Real, in this repository |
| [CMP version 0.18](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#1-provisioning-and-secure-defaults), Section 1 | Real, in this repository |
| [Decision CCB-2027-079](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) | Real, in this repository |
| The runner registered in GitLab, and its first plan and apply | Notional, would exist in a live system |

## How It Was Verified

- The deploy check fails if an Azure root is unlisted, if a pipeline root grants privileged access or sets policy, or if a pipeline root assigns a role outside the delegate list. It also fails if the template runs off the protected main branch, skips the policy gate, or applies anything but the reviewed plan. Its test rejects 11 broken setups.
- The management root's OpenTofu test confirms the delegate condition names the delegate roles and never Owner. The workload identity check fails if any other identity holds a role at the management group.
