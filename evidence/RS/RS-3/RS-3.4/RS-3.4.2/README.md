# RS-3.4.2: Post-Compromise Credential and Secret Reset/Rotation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-12-31, on the demo clock |
| Story | [RS-3.4](https://github.com/jessestarkey/Kestrel/issues/1264) |
| Issue | [#1266](https://github.com/jessestarkey/Kestrel/issues/1266) |
| Performed by | Owning teams, at the ISSM's direction |
| Approved by | Configuration Control Board, [CCB-2027-159](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-5 (partial), IR-4 (partial) |

## What Was Done

Rotation after an incident now reuses the mechanisms the Identity focus area and the KMP already field. The register names ten of them by file, including the secret rotator, CyberArk's policy manager, Keyfactor revocation, the KMP's signing key procedure, and rotate-krbtgt.yml. It adds no new rotation tool.

Scope follows what the adversary could have reached rather than what it was seen using. The worksheet reads the identity inventory and the secrets register. It rotates every vault object a compromised identity's grants reach, every secret in a compromised vault, and every Tier 0 credential when the incident reached Tier 0.

Rotation runs in four stages. Consumers move first, then state passphrases and signing keys, then the credentials that read the vault, and the krbtgt key last. A stage starts only when the one before it is verified. A group Managed Service Account is replaced rather than reset, since its password cannot be changed on demand.

A new detection raises any directory service account or service principal that still presents a rotated credential. The existing vault detection already raises a rotated secret its consumer has not read.

Items to confirm on a live system:
- That a group Managed Service Account cannot be forced to change its password, so replacement stays the method.
- The Entra ID sign-in result codes the detection reads, against the first failures the export delivers.

## Artifacts

| Artifact | Kind |
|---|---|
| [The eradication register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/eradication.yaml), rotation section | Real, in this repository |
| [The worksheet](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/eradication.py), with its test | Real, in this repository |
| [The rotation verification detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/eradication.yaml) | Real, in this repository |

## How It Was Verified

- The check confirms each mechanism's file exists, every rotation method in the secrets register and every service account kind has a mechanism, and the krbtgt key comes after every other stage.
- The test confirms a compromised identity's whole reach is rotated, consumers come before vault access, and a Tier 0 incident ends with the krbtgt key.
- The Splunk render and its checks pass with the detection.
