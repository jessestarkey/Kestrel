# ID-1.3.2: Identity Organization and Segmentation Strategy

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-03-15, on the demo clock |
| Story | [ID-1.3](https://github.com/jessestarkey/Kestrel/issues/18) |
| Issue | [#20](https://github.com/jessestarkey/Kestrel/issues/20) |
| Performed by | Platform Team (Tier 0 administrators) |
| Approved by | Configuration Control Board |
| Controls supported | IA-2 (full), AC-2 (partial) |

## What Was Done

The directory is divided so that no administrator reaches further than their job requires. Tier 0 sits in its own OU directly under the KESTREL OU. Its Entra ID administrative unit hides its membership, and only the Tier 0 identity administrators manage it.

Each team has its own OU, with child OUs for its users, role groups, and service accounts, mirrored in Entra ID as its own administrative unit. IT Operations administers those accounts through roles scoped to each unit, so it never holds tenant-wide account administration. Outside parties sit apart again, and departed accounts move to a Disabled OU.

Both halves are code. The Ansible role builds 51 OUs, and the OpenTofu root builds 12 administrative units with 36 scoped role assignments.

## Artifacts

| Artifact | Kind |
|---|---|
| [The `ad_structure` Ansible role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/ad_structure) and [its structure test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/ad-structure-dns.yml) | Real, in this repository |
| [The `identity/entra` OpenTofu root](https://github.com/jessestarkey/Kestrel/tree/main/infra/identity/entra) and [its tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/tests/segmentation.tftest.hcl) | Real, in this repository |
| [AMP, Section 1, Directory structure](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#1-identity-proofing-and-population-management) | Real, in this repository |
| [Decision CCB-2027-007](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| Apply output from the tenant and the domain controllers | Notional, would exist in a live system |

## How It Was Verified

- The OpenTofu tests pass with a mock provider. Every unit gets its three account roles, and only the Tier 0 identity administrators manage Tier 0, whose membership is hidden. A configuration giving IT Operations Tier 0 is rejected.
- The structure test renders every OU’s distinguished name and passes. Every OU is unique, Tier 0 sits apart from the teams, and every team has its three child OUs.
- Both run in the Validate infrastructure workflow, and the role passes ansible-lint at its strictest profile.
