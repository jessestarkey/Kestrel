# ID-3.6.2: Automated Secret Rotation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-02-02, on the demo clock |
| Story | [ID-3.6](https://github.com/jessestarkey/Kestrel/issues/121) |
| Issue | [#123](https://github.com/jessestarkey/Kestrel/issues/123) |
| Performed by | Platform Team, with the Tier 0 administrators |
| Approved by | Configuration Control Board, [CCB-2027-087](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-5(6) (partial) |

## What Was Done

AMP Section 3 said production Key Vault secrets rotate every 30 days "by Key Vault rotation policy". Microsoft's documentation says rotation policies cover keys only, and nothing rotated a secret. A 30-day cadence also cannot apply to a license or token another system issues. Section 3 now sets a cadence for each class of secret.

The secret rotator is a daily CronJob in its own namespace on Platform Prod's prod cluster. Each application has two database roles. Once fewer than 7 days remain on the credential, the rotator:
1. sets a new random password on the role not in use, signed in to the server as its own Entra principal
2. writes that role's name and password to the vault, each expiring in 30 days
3. waits for the CSI driver's next poll, then restarts the application

The old role keeps working until the new pods are up, so a rotation causes no outage. The rotator's identity may write only those four secrets, and the check fails any other identity holding a write role. Its Kubernetes role lets it restart only Dependency-Track's API server and Confluence. Its network policies reach only the vault's endpoint, the database endpoints, and the cluster's API server.

Secrets another system issues are replaced by their owners before they expire. The state passphrases, the server administrator passwords, and Dependency-Track's keyset are replaced yearly by a Tier 0 administrator, since replacing them means re-encrypting state or stored secrets.

A daily job on the key import host lists each vault's secret names and expiry dates, never their values, and compares them against the register. Splunk alerts a secret's owner 30 days before it expires. It raises a high finding for a secret that has expired, has no expiry date, outlives its cadence, was missed by the rotator, or differs between the vault and the register.

Items to confirm on a live system:
- That each application starts cleanly on the rotated role after the restart.
- The rotator's database rights, granted once per server by a Tier 0 administrator, and the two roles each server holds.
- That the key job's identity, with Key Vault Reader, can list secret names and dates.
- OpenTofu's fallback key re-encrypting a root's state at the first yearly replacement.

## Artifacts

| Artifact | Kind |
|---|---|
| [The rotator](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/rotate_secrets.py), with its test, and [its plan's build](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/build_rotation.py) | Real, in this repository |
| [The rotator's namespace, permissions, and CronJob](https://github.com/jessestarkey/Kestrel/tree/main/infra/kubernetes/secret-rotation) | Real, in this repository |
| [The expiry job](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/verify-secret-expiry.yml), [its script](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/secret_expiry.py) with its test, and [its detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/secret-expiry.yaml) | Real, in this repository |
| [The AMP, version 2.3](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan), Section 3 | Real, in this repository |
| The first rotation of each pair, and the first day's expiry results | Notional |
