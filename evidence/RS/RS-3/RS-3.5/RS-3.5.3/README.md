# RS-3.5.3: Contaminated Media and System Sanitization

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-12-13, on the demo clock |
| Story | [RS-3.5](https://github.com/jessestarkey/Kestrel/issues/1268) |
| Issue | [#1271](https://github.com/jessestarkey/Kestrel/issues/1271) |
| Performed by | Security Team (ISSM), with the owning teams |
| Approved by | Configuration Control Board, [CCB-2027-156](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-9, IR-9(3) |

## What Was Done

Each copy class names the sanitization method KESTREL proposes to the PSO, chosen from the media and the classification together. The PSO gave a standing direction on those methods, received as a Notional delivery. Flash-backed media, such as aircraft storage modules and workstation drives, is destroyed. Cloud copies are cryptographically erased, which NIST SP 800-88 Rev. 2 treats as a purge technique. Other disk copies are deleted with every version and then purged.

A copy caught in a locked backup cannot be deleted, so its backup set's key is destroyed under the KMP. The IL5 cloud provider confirmed, also as a Notional delivery, that a purged Key Vault key cannot be recovered. A second member of the owning team, or the ISSO, verifies each action. The incident record holds its method, media, serial, performer, and verifier.

Each class also names the clean replacement its people work from meanwhile. Examples are a fresh VDI desktop, spare storage modules loaded with the last certified package, and the last certified model no affected snapshot reaches.

Items to confirm on a live system:
- That the purge protection retention period on each vault holding a cryptographic erase key is recorded, since it delays the purge.

## Artifacts

| Artifact | Kind |
|---|---|
| [The spillage register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/spillage.yaml), sanitization, verification, and replacement fields, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/check_spillage.py) | Real, in this repository |
| [IRP, Section 6](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#6-classified-data-spillage-notification), sanitization | Real, in this repository |
| [The PSO's direction](delivery-pso-sanitization-direction.md) and [the IL5 provider's support](delivery-il5-sanitization-support.md) | Notional |

## How It Was Verified

- The check confirms flash media is destroyed, cloud copies are cryptographically erased, and every compliance-mode copy in the immutability register is sanitized by key destruction.
- It confirms every action is verified by a second person and recorded, and every class names its replacement.
- NIST SP 800-88 Rev. 2 (September 2025), Section 3.2, was read to confirm cryptographic erase is a purge technique. Microsoft Learn's Key Vault soft-delete overview was read to confirm a purge is permanent and purge protection delays it by 7 to 90 days.
