# RC-2.2.2: Backup Encryption Key Lifecycle Management

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-01, on the demo clock |
| Story | [RC-2.2](https://github.com/jessestarkey/Kestrel/issues/1315) |
| Issue | [#1317](https://github.com/jessestarkey/Kestrel/issues/1317) |
| Performed by | Tier 0 administrators, with the Platform Team |
| Approved by | Configuration Control Board, CCB-2027-093 |
| Controls supported | CP-9(8) (partial) |

## What Was Done

The KMP said backup set keys were escrowed and never rotated in place, but no key existed per set, and nothing said how long a key must outlive its copies. Each Veeam job now has its own RSA-3072 key pair in KeyControl, named for the job. The key rotates yearly, and new restore points take the new key.

A retired key stays able to decrypt for 400 days. The longest copy lives 372 days, the yearly immutable lock plus its monthly retention, so no rotation strands a copy. The check computes that figure from the backup policies and fails if the retention falls short.

The alternate site's KeyControl node holds every key. KeyControl's own backup, sealed under the nShield security world, is kept at the alternate site and never written into Veeam, since Veeam cannot restore the keys its own copies need. The backup coverage baseline now lists the key manager as a four-hour system that returns before any restore.

Each year, a restore at the alternate site decrypts one copy of each job with the data center's node switched off. That proves the keys are reachable without the data center. Destroying a job's key pair at both nodes sanitizes that job's copies, as the IRP's spill procedure uses.

Cloud copies sit under customer-managed keys in the key register, each rotating within a year. Azure Storage rewraps its account key on each new version, so an older version is never needed to read a copy.

Items to confirm on a live system:
- KeyControl's rotation schedule for each job key, and Veeam's daily fetch of the rotated public key.
- That KeyControl keeps a retired private key usable for decryption for 400 days.
- The first yearly recovery test with only the alternate site's node.

## Artifacts

| Artifact | Kind |
|---|---|
| [The backup access and encryption register](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/security.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/check_security.py), with its test | Real, in this repository |
| [The backup coverage baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/coverage.yaml) and [the key register](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/cmk-register.yaml) | Real, in this repository |
| [The KMP, version 0.15](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan), Sections 2 and 3 | Real, in this repository |
| The first rotation, and the first recovery test | Notional |
