# DA-3.12.2: Secrets Vault Monitoring and Threat Detection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-01, on the demo clock |
| Story | [DA-3.12](https://github.com/jessestarkey/Kestrel/issues/1065) |
| Issue | [#1067](https://github.com/jessestarkey/Kestrel/issues/1067) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-092](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4 (partial) |

## What Was Done

The KMP and the SIP said Defender for Key Vault watched every vault, but no subscription enabled it. Each spoke and the hub now enable it per vault, and continuous export writes its alerts to the security workspace. Splunk queries them every five minutes through a new input. The export goes to the workspace rather than through Defender XDR, whose integration with a DoD tenant Microsoft does not confirm.

Six detections now watch the vaults:
- one identity reading five or more secrets in 15 minutes
- any vault, key, secret, or certificate deleted
- any purge attempt, at critical
- a person changing a vault's properties, its diagnostic setting, or a policy exemption
- a Defender for Key Vault alert
- a vault's logs stopping for 26 hours, when the daily key job should have written to it

Items to confirm on a live system:
- That the `PerKeyVault` subplan is offered in Azure Government.
- That the continuous export named ExportToWorkspace delivers a sample alert to the workspace.
- That Defender for Key Vault alert types in the SecurityAlert table begin with `KV_`.

## Artifacts

| Artifact | Kind |
|---|---|
| Defender for Key Vault and continuous export in [each spoke](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/spoke/defender.tf) and [the hub](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/hub/defender.tf), with their tests | Real, in this repository |
| [The vault detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/vault-threat.yaml), the workspace input in [the platform register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/platform.yaml), and the rendered Splunk apps | Real, in this repository |
| [The KMP, version 1.0](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan), Section 5 | Real, in this repository |
| Defender's first sample alert in Splunk | Notional |
