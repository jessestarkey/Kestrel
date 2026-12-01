# DI-3.1.2: Configuration Frameworks

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-02-15, on the demo clock |
| Story | [DI-3.1](https://github.com/jessestarkey/Kestrel/issues/220) |
| Issue | [#222](https://github.com/jessestarkey/Kestrel/issues/222) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, through the CMP |
| Controls supported | CM-2 (partial) |

## What Was Done

DISA STIGs and SRGs are KESTREL's hardening basis, with the Cloud Computing SRG's IL5 requirements in the cloud, and the CMP records the choice and its tailoring.

On premises, the RHEL 9 STIG is applied through the SCAP Security Guide's STIG profile with OpenSCAP. Each approved deviation is listed in the role's variables and rendered as an XCCDF tailoring file. A deviation that is not listed cannot quietly exist on a host. None has been approved yet. In the cloud, the IL5 secure configuration initiative carries the requirements that Azure Policy can enforce.

## Artifacts

| Artifact | Kind |
|---|---|
| [CMP, Section 4, Frameworks](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#4-hardening-baselines-and-frameworks) | Real, in this repository |
| [The RHEL 9 STIG role, `infra/ansible/roles/stig_rhel9`](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/stig_rhel9) | Real, in this repository |
| [The IL5 secure configuration initiative](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/initiatives/kestrel-il5-secure-configuration.json) | Real, in this repository |
| ARF results from the first data center servers hardened with the role | Notional, would exist in a live system |

## How It Was Verified

- The role passes ansible-lint at its strictest profile in the Validate infrastructure workflow.
