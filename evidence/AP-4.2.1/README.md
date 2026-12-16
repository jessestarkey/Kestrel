# AP-4.2.1: Build-to-Deploy Artifact Hash/Signature Verification

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-01, on the demo clock |
| Story | [AP-4.2](https://github.com/jessestarkey/Kestrel/issues/624) |
| Issue | [#625](https://github.com/jessestarkey/Kestrel/issues/625) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-091](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-7(6) (partial), CM-14 (partial) |

## What Was Done

When the release runner assembles a release bundle, it records the SHA-256 digest of every file in a manifest, with each image by its digest. It refuses a symbolic link, an image not referenced by digest, and a tag that does not match the release. Cosign then signs the manifest with the release key in Key Vault, without the public transparency log. The bundle, the manifest, and its signature are kept for a year.

Before each deployment to a production spoke or an on-premises target, a verify job checks the manifest's signature against the release key's public half in the repository. It then checks every member against the manifest. The deployment job repeats both checks in its own workspace before it applies anything. Phase 1 covers the production spokes and the F35 on-premises targets.

Items to confirm on a live system:
- That `cosign verify-blob` accepts the bundle with the public key and without the transparency log.
- That the release key's public half reaches each on-premises target before the media, by its own path.

## Artifacts

| Artifact | Kind |
|---|---|
| [The manifest tool](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/bundle_manifest.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_bundle_manifest.py) | Real, in this repository |
| [The bundle integrity template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/bundle-integrity.gitlab-ci.yml) | Real, in this repository |
| [The bundle check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_bundle.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_bundle.py) | Real, in this repository |
| [The ASP, version 1.11](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 5 | Real, in this repository |
| The first signed manifest and its verification at deployment | Notional |

## How It Was Verified

- `python infra/pipeline/scripts/test_bundle_manifest.py` passes: a changed, missing, or added member and a wrong tag each fail. The symbolic link case runs only where the system allows links.
- `python infra/pipeline/check_bundle.py` passes, and `python infra/pipeline/test_check_bundle.py` rejects 9 broken copies, among them signature verification moved after the member check.
