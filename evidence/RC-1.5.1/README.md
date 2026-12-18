# RC-1.5.1: Automated Backup Policy Assignment/Binding to In-Scope Resources

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RC-1.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CP-9 (partial) |

## What Was Done

Each resource now takes its backup policy from its recovery-objective tag, by rules that choose the mechanism by the resource's kind and segment, never by its name. The cloud rules cover every resource type the OpenTofu creates, and the data center rules cover every Ansible inventory group. Each rule binds to a mechanism, such as the Veeam agent, a service export, point-in-time restore, or Blob versioning, and the binding file names the code that enforces it. A host a rule marks as rebuilt states why it holds no data.

The database module now reads its retention from the tagged policy rather than a fixed number, within the 7 to 35 days PostgreSQL flexible servers allow. A report binds an asset export and lists each resource with its policy and mechanism. A resource with no matching rule, or no valid tag, is reported as an exception for its owning team. No Azure Policy definition was built, since the retention alias could not be confirmed. The Recovery Services vault is planned for the first stateful virtual machine, by 2028-12-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [`binding.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/binding.yaml), [the binding check and report](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/binding.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/test_binding.py) | Real, in this repository |
| [The database module](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/databases/main.tf) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/databases/tests/databases.tftest.hcl) | Real, in this repository |
| [The sample asset export](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/fixtures/assets-export.json) | Notional, a test fixture |
| [The Contingency Plan](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan), Section 4, Binding each resource to its policy | Real, in this repository |

## How It Was Verified

- The binding check passes, binding all 55 inventory hosts and every resource type the OpenTofu creates.
- Its test rejects 11 broken copies, including a type no rule binds, a host no rule binds, and a planned mechanism past its date. It also confirms the report binds the sample export and flags its untagged and unmatched resources.
- The OpenTofu test confirms a server tagged with the 7-day objective keeps 7 days of restore points.
