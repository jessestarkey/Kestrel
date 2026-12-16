# DA-3.6.2: Key Access Monitoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-01, on the demo clock |
| Story | [DA-3.6](https://github.com/jessestarkey/Kestrel/issues/1046) |
| Issue | [#1048](https://github.com/jessestarkey/Kestrel/issues/1048) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-092](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-6(9) (partial) |

## What Was Done

Every Key Vault operation already reached Splunk through the security workspace, and every HSM operation through the modules' audit log. Nothing looked at them for misuse. Six detections now do, built on patterns rather than raw counts:
- an operation Key Vault refused
- an identity decrypting or unwrapping more than 100 times in an hour and more than three times its busiest hour of the previous two weeks
- any key, secret, or certificate backup, restore, or release, which KESTREL never does
- a role assignment change on a vault, high when a person made it and low when the pipeline did
- an HSM key export, destruction, or access rule change, which the Security Team matches to its job run or ceremony

Each finding names the calling identity, taken from the user principal name, the application ID, or the object ID, whichever the record holds. The access change detections also watch the one path policy cannot close, a Tier 0 administrator granting a new service principal key use.

Items to confirm on a live system:
- The identity column names in the AzureDiagnostics table for Key Vault records.
- The nShield audit log's command names for export, destruction, and access rule changes.
- That the bulk decryption baseline stays quiet over the first two weeks of normal traffic.

## Artifacts

| Artifact | Kind |
|---|---|
| [The key access detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/key-access.yaml), and the rendered Splunk apps | Real, in this repository |
| [The KMP, version 1.0](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan), Section 5 | Real, in this repository |
| The first week of findings and their dispositions | Notional |
