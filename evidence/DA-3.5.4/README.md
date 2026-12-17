# DA-3.5.4: Key Escrow and Recovery Procedures

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-07-18, on the demo clock |
| Story | [DA-3.5](https://github.com/jessestarkey/Kestrel/issues/1041) |
| Issue | [#1045](https://github.com/jessestarkey/Kestrel/issues/1045) |
| Performed by | Platform Team (Tier 0 administrators), with the ISSM |
| Approved by | Configuration Control Board, [CCB-2027-122](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-12(1) (full) |

## What Was Done

KMP Section 3 already said backup keys were escrowed and that a recovery needed two approvals, but nothing declared which keys were escrowed or how each came back. An escrow register now does, and a check holds it to the files that set each key up. It names three escrowed classes, chosen by one test: whether losing the key leaves data unreadable.

1. **Backup job keys.** The alternate site's KeyControl node holds every key, and KeyControl's sealed backup sits there too, so a lost data center node costs no backup set.
2. **The security world.** The standby HSM holds the world files, so every key the HSMs hold, the customer-managed key originals included, survives the data center.
3. **Customer-managed keys.** Each recovery vault holds the same key, and the original can be re-imported from the HSMs under the kek-export quorum.

Signing keys, datalink traffic keys, certificates, and key exchange keys are not escrowed, and the register records why for each. Losing one destroys no data, so a new key replaces it.

A recovery is allowed only when the operational key is lost, destroyed, or unusable. The ISSM and a Tier 0 administrator both approve it on a Key Recovery request, two other card holders perform it under the guarding card set's quorum, and the Security Team is told. The new Key Escrow and Recovery runbook sets out each step. Recovery is rehearsed each year at the alternate site against one real key of each class, first by 2028-10-16, with each record filed beside this one by year.

Items to confirm on a live system:
- That a KeyControl node rebuilt from its sealed backup at the alternate site serves every backup job's key, which the first rehearsal shows.
- That the Key Recovery request type exists in Jira Service Management with both approval steps.

## Artifacts

| Artifact | Kind |
|---|---|
| [The escrow register](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/escrow.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/check_escrow.py) and its test | Real, in this repository |
| [The Key Escrow and Recovery runbook](https://github.com/jessestarkey/Kestrel/wiki/Key-Escrow-and-Recovery) | Real, in this repository |
| [KMP, Section 3, Key Lifecycle Management](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan#3-key-lifecycle-management), Escrow and recovery | Real, in this repository |
| The Key Recovery request type, and the first rehearsal's record | Notional |

## How It Was Verified

- The check passes on the committed register. It confirms each escrowed class sits away from the site it operates at, behind a card set with a quorum of two or more, and that the approvers match the separation register.
- Its test rejects 13 broken copies. These include a recovery one approver can authorize, approvers who also perform, escrow at the same site, and escrow behind a single card. They also include backup settings that escrow elsewhere, a rehearsal every two years, and a KMP that does not link the runbook.
