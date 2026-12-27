> **Notional system.** KESTREL is fictional. This page stands in for a runbook in KESTREL's self-hosted Confluence.

# Key Escrow and Recovery

| Field | Value |
|---|---|
| Executes | DA-3.5: Key Lifecycle Automation, under the [Key Management Plan](Key-Management-Plan), Section 3 |
| Owner | Platform Team (Tier 0 administrators) |
| Reviewed by | ISSM |
| Version | 1.0.1, reviewed with no change on 2030-07-22, from 1.0, approved in [CCB-2027-122](Configuration-Control-Board-Decision-Log) |

### Version History

| Version | Date | Author | Description of Changes |
|---|---|---|---|
| 1.0 | 2028-07-18 | Platform Team (Tier 0 administrators) | First issue, approved by the Configuration Control Board in CCB-2027-122 |
| 1.0.1 | 2030-07-28 | Platform Team (Tier 0 administrators), with the ISSM | The first review, of 2030-07-22 under POAM-2030-021, read against escrow.yaml and the recoveries held under it, with no step needing change. Approved in CCB-2027-208 |

## Purpose

This runbook recovers an escrowed key when the operational copy is lost, destroyed, or unusable. A key is escrowed only when its loss would leave data unreadable. The escrowed key classes, their sites, and the card sets that guard them are declared in [`infra/crypto/keys/escrow.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/escrow.yaml). A check in the Validate infrastructure workflow holds that file to the security world, the separation register, and the backup key settings.

## What Is Escrowed

| Key class | Operates at | Escrow copy | Guarded by |
|---|---|---|---|
| Backup job keys | KeyControl node dc-kc-01, at the mission data center | KeyControl node alt-kc-01, and KeyControl's sealed backup, at the alternate site | The administrator card set, two of four |
| The security world | hsm-dc-1 and hsm-dc-2, at the mission data center | The world files on hsm-alt-1, at the alternate site | The administrator card set, two of four |
| Customer-managed keys | Each spoke's Key Vault, in US Gov Virginia | The recovery vault in US Gov Arizona, and the original in the security world | The kek-export card set, two of three |

Datalink traffic keys, signing keys, certificates, and key exchange keys are not escrowed. Losing one destroys no data, so a new key replaces it, as the register records for each.

## Roles

A recovery has three roles, and one person never holds two of them:

- **Requester.** The team whose service lost the key, or the Security Team. The requester opens a Key Recovery request in Jira Service Management, naming the key, what happened to it, and the data it leaves unreadable.
- **Approvers.** The ISSM and a Tier 0 administrator. Both approve on the request before any card is inserted.
- **Performers.** Two administrator card holders other than either approver. They supply the quorum at the module.

## Conditions

A recovery is allowed only when the operational key is in one of three conditions:

1. **Lost.** No copy can be found where the key should be, such as a deleted vault key past its soft delete, or a KeyControl node that failed.
2. **Destroyed.** The key was destroyed before its time, by mistake or by a failed module.
3. **Unusable.** The key exists but cannot be used, such as a vault that cannot be reached during a regional outage.

A recovery is never used to read data an approver could not otherwise read. Nor does it bring back a key the KMP had destroyed, such as a backup set's key destroyed for a spill.

## Steps

1. **Request.** The requester opens the Key Recovery request with the key's name, its condition, and the incident or change record that found it.
2. **Approve.** The ISSM and a Tier 0 administrator each approve the request. The Security Team is told when the request opens.
3. **Recover.** The two performers go to the alternate site, or bring the standby module's files to a rebuilt one, and restore the key as the register sets for its class. A backup job key comes back by rebuilding a KeyControl node from the sealed backup. A key the security world holds comes back by loading the world from hsm-alt-1. A customer-managed key comes back by re-importing its original into the rebuilt vault through the BYOK path.
4. **Verify.** The requester confirms the data the key protects decrypts again, such as a test restore of the affected backup job.
5. **Close.** The performers attach the ceremony record to the request, and the Security Team matches the HSM and KeyControl audit records to it.

## Rehearsal

Recovery is rehearsed each year at the alternate site, against real escrowed material rather than test keys. Each rehearsal recovers one key of every escrowed class, as the register's `rehearsed_by` field sets out. The backup rehearsal decrypts one copy of each job with the data center's KeyControl node switched off. The first rehearsal is due 2028-10-16, and each record is filed under `evidence/DA/DA-3/DA-3.5/DA-3.5.4/` by year.
