# RC-2.3.1: Immutability Configuration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-06-03, on the demo clock |
| Story | [RC-2.3](https://github.com/jessestarkey/Kestrel/issues/1318) |
| Issue | [#1319](https://github.com/jessestarkey/Kestrel/issues/1319) |
| Performed by | Platform Team, with the Tier 0 administrators |
| Approved by | Configuration Control Board, [CCB-2027-112](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CP-9 (partial) |

## What Was Done

The Contingency Plan said every copy was held in compliance mode, but only one copy was. The Platform Team checked each place a backup lands against what can release its lock, and found three gaps.

First, the hardened repositories at both sites lock files with the Linux immutable attribute, which root on the repository can clear. Root sits in a dual control safe and SSH is off, but that is governance mode, not compliance mode. Second, Veeam sets each version's lock in the Arizona store itself. Azure creates a per-version lock unlocked, and the action that sets it can also shorten or delete it. Veeam supports neither a default policy on its container nor locked per-version policies, so that copy cannot reach compliance mode under a supported configuration. Third, setting that lock needs the runAsSuperUser data action, which Storage Blob Data Contributor lacks, so Veeam's application could not have set its locks at all.

The fix gives every backup set one off-site copy that no account can unlock. The parent organization hosts three StorageGRID storage nodes at the alternate site, which NetApp installed under contract C16 as the grid's second site (see [the capacity delivery](delivery-alternate-site-capacity.md)). Their bucket, kestrel-backup-alt, is created with S3 Object Lock and no default retention, and Veeam writes each object under compliance-mode retention. The copy job now sends each restore point there as well, over F19. The hardened repositories stay as the fast-restore copies at each site.

In Arizona, a new role carries only runAsSuperUser, assigned to Veeam's application on its own container. Blob soft delete is off, since Veeam does not support it. The shared home's container policy was already locked, and the provider confirmed that locked policies sit inside the IL5 scope in US Gov Arizona (see [the provider delivery](delivery-il5-provider.md)).

The immutability register records each copy's lock, its mode, and who could release it. A check holds it to the jobs, the store's OpenTofu, the role, and the Contingency Plan. The plan's Section 4 now gives the lock period per objective and the mode of every copy. The lock is proven each quarter by a privileged deletion and a shortened retention against a test restore point in each compliance-mode copy.

The Arizona copy of the Veeam jobs stays in governance mode, which is a residual risk. Anyone holding the Veeam application's credential could remove those locks and then delete the copies. The alternate site's bucket still holds every set, so this risk reduces copies rather than removing the last one. If a later Veeam release writes locked policies, the Arizona copy moves to compliance mode.

Items to confirm on a live system:
- The S3-compatible repository cmdlets and their parameters on the installed Veeam release, before the role's first run.
- That Veeam writes compliance-mode retention on each object in kestrel-backup-alt, read from one object's retention.
- Which lock mode the installed Veeam release writes in Arizona, read from one version's immutability policy.
- The grid's global S3 Object Lock setting, and that the bucket's ILM rule is compliant and places both copies at the alternate site.
- The first quarterly lock proof, with both privileged requests refused.

## Artifacts

| Artifact | Kind |
|---|---|
| [The immutability register](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/immutability.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/check_immutability.py), with its test | Real, in this repository |
| [The backup jobs](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/jobs.yaml) and [the veeam_jobs role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/veeam_jobs) | Real, in this repository |
| [The immutable backup store](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/backup/main.tf), with its OpenTofu test | Real, in this repository |
| [The Contingency Plan](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan), Section 4 | Real, in this repository |
| [The capacity delivery](delivery-alternate-site-capacity.md) and [the provider delivery](delivery-il5-provider.md) | Notional |
| The bucket's Object Lock configuration and the first lock proof's refusals | Notional |

## How It Was Verified

- The immutability check fails if any Veeam backup job has no off-site copy in compliance mode, or if a non-Veeam job writes to a store that is not.
- It fails if the bucket loses Object Lock, versioning, or its compliant ILM rule, or gains a default retention.
- It fails if blob soft delete is turned on in Arizona, or if any role but Veeam's carries runAsSuperUser.
- It fails if the Contingency Plan's lock periods or copy modes differ from the register.
- The store's OpenTofu test passes with the new role and without blob soft delete.
- Microsoft's documentation confirms a per-version policy is created unlocked and that runAsSuperUser sets and deletes it. Veeam's documentation confirms compliance-mode retention on S3-compatible storage, and Veeam KB 4416 rules out blob soft delete and default policies.
