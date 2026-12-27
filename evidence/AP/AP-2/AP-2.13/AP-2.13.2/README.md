# AP-2.13.2: Automated Image Signing in Build Pipeline

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-08, on the demo clock |
| Story | [AP-2.13](https://github.com/jessestarkey/Kestrel/issues/553) |
| Issue | [#555](https://github.com/jessestarkey/Kestrel/issues/555) |
| Performed by | Platform Team, with the Tier 0 administrators |
| Approved by | Configuration Control Board |
| Controls supported | None, since the outcome's mappings are carried by AP-2.13.3 |

## What Was Done

Every team's pipeline includes the [signing template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/image-signing.gitlab-ci.yml). It signs the image the job just pushed, by digest, inside the same build, and then verifies the signature it made. Dev/test builds sign with the dev/test key, and the release pipeline signs with the release key once Certification to Field approves the release. Vendor images are signed the same way by the job that scans them after the mirror fetches them.

Cosign comes into the job image, build-base 2027.11.1, from Sigstore's own image through Artifactory's GitHub registry remote. That remote serves only the projects KESTREL names, as does the new Docker Hub remote for Gatekeeper.

## Artifacts

| Artifact | Kind |
|---|---|
| [The signing template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/image-signing.gitlab-ci.yml) and [the job image](https://github.com/jessestarkey/Kestrel/blob/main/infra/images/containers/build-base/Containerfile), with Cosign | Real, in this repository |
| [The package sources](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/repositories.yaml), with the Docker Hub and GitHub registry remotes | Real, in this repository |
| [Decision CCB-2027-036](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| A signed image and its signature in Artifactory | Notional, would exist in a live system |

## How It Was Verified

- The [admission check](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/admission/check.py) confirms Gatekeeper fails closed with Ratify, prod trusts only the release key, and each trusted key is a P-384 public key matching an HSM key in a platform vault. It also confirms the signing template signs by digest without the public transparency log, and only the release runner may use the release key. [A test](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/admission/test_check.py) proves it rejects ten broken settings, such as a webhook that fails open.
- The package source check confirms Cosign, Gatekeeper, and Ratify all come through Artifactory from the namespaces each remote allows.
