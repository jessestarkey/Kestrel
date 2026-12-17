# DI-6.1.3: CMP Periodic Review and Revision

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-07-18, on the demo clock |
| Story | [DI-6.1](https://github.com/jessestarkey/Kestrel/issues/312) |
| Issue | [#315](https://github.com/jessestarkey/Kestrel/issues/315) |
| Performed by | Platform Team lead |
| Approved by | Configuration Control Board, [CCB-2027-122](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-9 |

## What Was Done

The Platform Team lead held the CMP's first periodic review as Phase 2 opened, ahead of its annual date of 2029-03-27. The review compared the Platform Team's sections, the roles and Sections 1 to 7 and 14, with what Phase 1 built. It also checked every activity those sections trace against the board. The network sections, 8 to 12, were left to their own Phase 2 work, which revises them in the same batch.

## Findings

| Finding | Section | Correction |
|---|---|---|
| The Document Control table named SIP version 0.29, although the SIP is at 1.2 | Document Control | Now names SIP 1.2 |
| The secure defaults table and the asset inventory said seven required tags, though the tagging framework, the policy, and the plan rules require eight since version 0.19 | 1 | Now says eight. The tagging framework's and inventory schema's comments said seven as well, and now say eight |
| Section 4 said tags are denied from Phase 2, but the management group still assigned the tag policy in Audit after Phase 2 opened | 4 | The management root now assigns it in Deny, and a test holds it there. The tagging check already confirms every root carries the eight tags |
| Section 3 said Ansible Automation Platform's PostgreSQL 15 moves by 2028-06-30, a date that has passed | 3 | Now gives 2028-09-30, under risk acceptance ACC-2028-004 as extended on 2028-06-27, which the refresh register already records |
| Section 3's table said server drives are wiped before the server leaves, and Section 14 let repaired components leave after a Blancco purge | 3, 14 | Both now follow Media Protection Procedures Section 3, which destroys any KESTREL drive before it leaves |
| Section 2 traced only GV-5.11.1 of the impact analysis work, and said nothing of verifying controls after a change | 2 | Now traces GV-5.11.1 to GV-5.11.4, and records post-change verification on the SIA record |
| Section 4 traced NE-1.2.1 and NE-1.2.3 but not NE-1.2.2, whose management plane hardening its network devices paragraph describes | 4 | Now traces NE-1.2.1 to NE-1.2.3 |
| Section 7 said nothing of file integrity monitoring, boot integrity, or where the EDR sensor runs, though each was built in Phase 1 | 7 | Added the three rules, and their traces |

The review also found that the VDI session hosts have no EDR sensor yet, since they onboard in their host pool build. Section 7 now says so rather than implying full coverage.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Configuration Management Plan](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan), its Periodic Review and Revision section, and each correction above | Real, in this repository |
| [The management group's tag policy assignment](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/management/variables.tf), now Deny, and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/management/tests/management.tftest.hcl) | Real, in this repository |
| The next annual review's issue on the board | Notional, scheduled through the recurring cycles |

## How It Was Verified

- The CMP check passes, with its 38 built baselines each checked in the workflow, and its generator confirms the class and baseline tables match the register.
- The management root's OpenTofu tests pass, including the new one that holds the tag policy in Deny.
- The inventory check confirms the required tags agree in all three places.
