# AI-8.13.1: Offline Model Package Signing

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-29, on the demo clock |
| Story | [AI-8.13](https://github.com/jessestarkey/Kestrel/issues/918) |
| Issue | [#919](https://github.com/jessestarkey/Kestrel/issues/919) |
| Performed by | ML Team, with Fleet Operations |
| Approved by | Configuration Control Board, [CCB-2027-139](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-7(6) (partial) |

## What Was Done

A new package job assembles a certified model into one offline package of seven members: weights, configuration, preprocessing assets, version, AI-BOM, model card, and certification record. The manifest records each file's SHA-384 digest and size. The job signs the manifest with the dev/test key where it is built and pushes the package with ORAS. It refuses a package that carries a public key.

An edge package then goes to the HSM signing host for the fleet counter-signature after Certification to Field. The Phase 2 spares package is a test model that passed the certification gate.

Items to confirm on a live system:
- The PKCS#11 Cosign build counter-signs a package under the card quorum, owned by Fleet Operations, on the spares in Phase 2.

## Artifacts

| Artifact | Kind |
|---|---|
| [The package script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/offline_package.py) | Real, in this repository |
| [The package job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/training.gitlab-ci.yml) | Real, in this repository |
| The spares test package and its fleet counter-signature | Notional, would exist in a live system |

## How It Was Verified

- [The package test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_offline_package.py) builds a package and confirms the manifest names every file. It refuses to build one missing its model card.
