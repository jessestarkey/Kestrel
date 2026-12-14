# ID-3.6.1: NPE Credential Vault Integration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-02-02, on the demo clock |
| Story | [ID-3.6](https://github.com/jessestarkey/Kestrel/issues/121) |
| Issue | [#122](https://github.com/jessestarkey/Kestrel/issues/122) |
| Performed by | Platform Team, with the Tier 0 administrators |
| Approved by | Configuration Control Board, [CCB-2027-087](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-5(6) (partial), IA-5(7) (partial) |

## What Was Done

Every non-person secret KESTREL's cloud workloads use was already held in its own spoke's Key Vault and read through the Secrets Store CSI driver under a workload grant. Nothing listed those secrets in one place, though, or tied each one to an owner and a rotation method.

The new secrets register, `infra/identity/secrets.yaml`, lists all 23 vaulted secrets, two in the DMZ and 21 in Platform Prod. Each entry names its vault, its owner, its class, how it is rotated, and its longest life. It also lists the six Tier 0 OpenTofu roots' state passphrases, held in CyberArk.

Building the register turned up a gap. The deploy register said those passphrases sit in CyberArk's "Tier 0 safe", but no safe held them. A new dual-control safe, KESTREL-Tier0State, now does, with the Tier 0 Key Custodians as its users and the ISSOs as approvers. OpenTofu reads a passphrase rather than using it through a recorded session, so this is the one safe whose users may retrieve a value, and only after an approver confirms. No password manager rotates its passphrases, since each replacement re-encrypts the state.

A new check, `check_secrets.py`, fails any of these:
- a secret in a vault that the register does not list, or the reverse
- a workload grant or a CSI mount of a secret the register does not place in that vault
- a Kubernetes manifest that writes a secret's value into a Secret
- a pipeline root or a Tier 0 root whose state passphrase is not held where the deploy register says
- a class and rotation method that do not fit, or a cadence longer than the AMP allows

Its test rejects 18 broken copies.

## Artifacts

| Artifact | Kind |
|---|---|
| [The secrets register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/secrets.yaml) | Real, in this repository |
| [The secrets check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_secrets.py), with its test | Real, in this repository |
| [The privileged access policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/privileged.yaml), with the KESTREL-Tier0State safe | Real, in this repository |
| [The AMP, version 2.3](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan), Section 3 | Real, in this repository |
| The KESTREL-Tier0State safe, holding the six passphrases | Notional |
