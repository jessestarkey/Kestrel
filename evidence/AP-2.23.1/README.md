# AP-2.23.1: Pipeline-as-Code Signing and Verification

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-07-18, on the demo clock |
| Story | [AP-2.23](https://github.com/jessestarkey/Kestrel/issues/585) |
| Issue | [#586](https://github.com/jessestarkey/Kestrel/issues/586) |
| Performed by | Platform Team, with the Security Team for the trusted key |
| Approved by | Configuration Control Board, [CCB-2027-121](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-14 (partial), SA-10 (partial) |

## What Was Done

Each release of the platform pipeline templates is now signed at a key ceremony, out of every runner's reach. On a protected release tag, [the manifest job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/template-signing.gitlab-ci.yml) writes the SHA-384 digest of every file in the tagged tree. Two of three Platform Team key officers rebuild the manifest from a clean clone, compare the two with [the manifest script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/template_manifest.py), and sign it with Cosign through the nShield HSMs. The key sits in a new two-of-three card set in the security world, never left inserted.

[The integrity job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/pipeline-integrity.gitlab-ci.yml) now downloads its release's manifest and signature, verifies the signature, and checks every file of its clone with `sha384sum` before running anything from it. [The guard](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/pipeline_guard.py) then applies rule (4) to the project's own pipeline. It refuses any platform template included from a release with no signed manifest, a signature that does not verify, or a file that differs from the manifest.

The public key reaches the guard from the security policy project, through [the trust file](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/security-policies/template-trust.gitlab-ci.yml) the policy includes, so changing the templates project alone cannot replace it. The platform group refuses duplicate generic packages, so a published manifest cannot be swapped after the ceremony.

## Artifacts

| Artifact | Kind |
|---|---|
| [The manifest script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/template_manifest.py), the guard's rule (4), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_pipeline_guard.py) | Real, in this repository |
| [The public key](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/signing/pipeline-template-signing.pub), the card set in [the security world](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/hsm/security-world.yaml), and the entry in [the cryptographic inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/inventory.yaml) | Real, in this repository |
| Rule (7) of [the GitLab check](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/check.py), and the package setting in [the protection settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/protected-branches.yaml) | Real, in this repository |
| The first signing ceremony's record, and the signed manifests of the current release and the release carrying these checks | Notional, would exist in a live system |

## How It Was Verified

- The guard's test accepts the approved pipelines and refuses 18 ways around review. Six are new: an edited template, a release with no manifest, a manifest signed by another key, a manifest rewritten to match an edit, an unlisted template, and no key.
- The GitLab check confirms the key comes from the security policy project and matches the repository's copy, and that the job verifies its clone before running the guard. It also confirms the card set needs two officers and manifests cannot be replaced. Its test rejects 22 broken settings, four of them new.
- The security world, inventory, and key separation checks pass with the new card set and entry.
