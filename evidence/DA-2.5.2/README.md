# DA-2.5.2: Data Classification-to-Key-Ownership-Tier Mapping

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-27, on the demo clock |
| Story | [DA-2.5](https://github.com/jessestarkey/Kestrel/issues/1021) |
| Issue | [#1023](https://github.com/jessestarkey/Kestrel/issues/1023) |
| Performed by | Platform Team (Tier 0 administrators), with the Data Team |
| Approved by | Configuration Control Board, [CCB-2027-098](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-12 (partial) |

## What Was Done

The KMP's key ownership table existed only as prose, so the provisioning policy and the compliance comparison could not read it. The mapping is now published once, as data, in the ownership file. It maps each CCSD information type, rows 1 to 18, and synthetic or sanitized dev/test data to a tier. Those are the labels Data Discovery, Labeling, and Classification writes, so the mapping follows the label, not the system that holds it.

Each consumer now reads that one file:
1. **The key register.** Every key lists the classes it protects, and each class's tier must be one a cloud key may serve. Row 13, held only in the HSMs, can never appear there.
2. **The provisioning policy.** The ownership file names the resource types Azure Policy must deny without a customer-managed key, and the definition in the encryption at rest initiative that denies each. The check confirms each definition is in the initiative, evaluates that type, and defaults to Deny. Machine Learning workspaces are listed as reported, not denied.
3. **The compliance comparison.** `encryption_compliance.py` reads which spokes the platform-managed tier is open to, which today is none, so every platform-keyed resource is a finding.
4. **The KMP.** Its table now carries a Tier column, and the check fails if the table and the file disagree.

No tier was left without a class, so none was removed. The platform-managed tier stays defined because the SADD allows it for synthetic data. However, no class or spoke uses it today.

## Artifacts

| Artifact | Kind |
|---|---|
| [The key ownership file](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/ownership.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/check_ownership.py) and its test | Real, in this repository |
| [The key register](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/cmk-register.yaml), with each key's classes | Real, in this repository |
| [The encryption compliance comparison](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/encryption_compliance.py), with its test | Real, in this repository |
| [The KMP](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan), Section 2, version NEXT | Real, in this repository |

## How It Was Verified

The ownership check passes and rejects 13 broken copies, including a KMP table that disagrees with the file and a denied type whose definition is missing from the initiative. The comparison's test shows that opening a spoke to platform keys clears only that spoke's platform-key finding, and that no spoke is open today. The key register's own check and test still pass with the new field.
