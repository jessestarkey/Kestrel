# DA-3.6.1: Separation of Duties Enforcement

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-01, on the demo clock |
| Story | [DA-3.6](https://github.com/jessestarkey/Kestrel/issues/1046) |
| Issue | [#1047](https://github.com/jessestarkey/Kestrel/issues/1047) |
| Performed by | Platform Team, with the Tier 0 administrators and the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-092](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-5 (partial) |

## What Was Done

KMP Section 5 said no identity holds two of the administer, use, and audit roles, but nothing named who held them or tested it. A register now names the holders of each role for Key Vault, the nShield HSMs, and the issuing authorities, and who authorizes administration and use of each. A check in the Validate infrastructure workflow tests it against the vault module, the identity baseline, the security world, and Azure Policy. Its test proves 18 broken settings are rejected.

Three gaps were found and closed:
1. An Owner or User Access Administrator could grant a person a Key Vault data role. A new Azure Policy definition denies Key Vault Administrator, Purge Operator, and Data Access Administrator to everyone, and every role that reads a secret or uses a key to anything but a service principal.
2. A vault switched to access policies would let a Contributor grant itself data access. A second definition denies a vault without role-based authorization. Both sit in the IL5 secure configuration initiative.
3. The issuing authorities did not enforce role separation. The new `adcs_authority` Ansible role turns it on, so AD CS refuses every action to an account holding two CA roles.

The ISSM and ISSOs 1 and 2 hold HSM cards from the security world's ceremony, which conflicts with their audit role. The register records a compensating rule: ISSO 3, who holds no card, reviews their card sets' records, and escrow approvers never perform the recovery. One path stays open. A Tier 0 administrator holding Owner could create a service principal and grant it a key user role, which policy cannot tell from a real workload. The key access detections raise it instead.

Items to confirm on a live system:
- That Azure Policy in Azure Government evaluates the role assignment aliases `roleDefinitionId` and `principalType`, which Microsoft's alias list does not show.
- That the role separation definition denies a test grant of Key Vault Secrets User to a person, and allows one to a workload identity.
- That `certutil -setreg CA\RoleSeparationEnabled 1` takes effect on each issuing authority after the restart.
- That the board accepts the compensating rule for card-holding auditors, or moves the cards at the next ceremony.

## Artifacts

| Artifact | Kind |
|---|---|
| [The separation register](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/separation.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/check_separation.py) and its test | Real, in this repository |
| [The role separation policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/definitions/kestrel-keyvault-role-separation.json) and [the authorization model policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/definitions/kestrel-keyvault-rbac-authorization.json) | Real, in this repository |
| [The `adcs_authority` role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/adcs_authority), with its settings test | Real, in this repository |
| [The KMP, version 1.0](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan), Section 5 | Real, in this repository |
| The policies' first compliance scan and the first denied test grant | Notional |
