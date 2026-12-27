# AP-2.7.1: Internal Package Proxy Deployment and Upstream Scoping

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-04, on the demo clock |
| Story | [AP-2.7](https://github.com/jessestarkey/Kestrel/issues/528) |
| Issue | [#529](https://github.com/jessestarkey/Kestrel/issues/529) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | SR-3 (partial), SR-4(3) (partial) |

## What Was Done

Artifactory in Platform Prod now holds one remote and one local repository for each ecosystem KESTREL builds in: Go, Python, npm, Maven, and Cargo. Each remote fetches only from its ecosystem's approved upstream, recorded in [the package sources](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/repositories.yaml). Builds resolve through one virtual repository per ecosystem, except Cargo, which Artifactory cannot join this way. Container images come from three image repositories, Iron Bank and GitLab upstream and KESTREL's own platform repository.

The firewall's F30 package sources lacked registry.gitlab.com, which the runner helper and scanner images need, and any host for Go or Rust. [The rule base](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml) now names only the nine hosts the repositories reach. The job image, build-base 2027.11, points Python at the virtual repository, and the runners moved to it. Decision CCB-2027-034 then corrected the runner helper and Iron Bank base image paths, which did not match their upstream registries.

Maven's remote refuses an artifact whose checksum is missing or wrong. The other ecosystems rely on the hashes in each project's lockfile or go.sum, which only the installing client checks.

## Artifacts

| Artifact | Kind |
|---|---|
| [The package sources](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/repositories.yaml) and [the OpenTofu root](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/main.tf) that builds them | Real, in this repository |
| [The repository check](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/check.py), [its test of broken setups](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/test_check.py), and [the OpenTofu tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/tests/artifactory.tftest.hcl) | Real, in this repository |
| [The rule base](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml), with F30's package sources | Real, in this repository |
| [The job image](https://github.com/jessestarkey/Kestrel/blob/main/infra/images/containers/build-base/Containerfile) and [the runners](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/runners.yaml) | Real, in this repository |
| Decisions [CCB-2027-033 and CCB-2027-034](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The Artifactory instance's applied configuration and a test resolution through each virtual repository | Notional, would exist in a live system |

## How It Was Verified

- The repository check confirms each ecosystem names its upstream, hosts, reserved names, and repositories, and that every language the ASP approves has one. It also confirms the firewall's F30 package sources match the hosts the repositories reach, and that every image the runners and Containerfiles use comes from Artifactory. A test proves the check rejects nine broken setups, such as a remote that does not exclude the reserved names.
- The OpenTofu tests confirm, against a mock provider, that every remote excludes the reserved names and fails the build when its upstream is unreachable. They also confirm every local repository takes priority resolution and comes first in its virtual repository, and that Xray indexes every repository.
- The Panorama rule base tests and the pipeline check pass with the added hosts and the new job image.
