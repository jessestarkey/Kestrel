# AP-2.7.2: Internal Namespace Reservation and Public Fallback Prohibition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-04, on the demo clock |
| Story | [AP-2.7](https://github.com/jessestarkey/Kestrel/issues/528) |
| Issue | [#530](https://github.com/jessestarkey/Kestrel/issues/530) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | None, since the outcome's mappings are carried by AP-2.7.1 |

## What Was Done

KESTREL's own packages carry a reserved name: the kestrel.mil module path for Go, a kestrel- prefix for Python and Rust, the @kestrel scope for npm, and the mil.kestrel group for Java. Each remote repository excludes those names, so Artifactory never fetches them from a public index. A build that cannot find an internal package fails, rather than taking a stranger's package with the same name.

Each local repository also takes priority resolution, so where a name exists in both, only KESTREL's metadata is used. Go's virtual repository follows no go-import redirect, so a module cannot pull from a source the firewall does not allow. ASP version 0.2 records the reserved names and keeps the list of internal package names inside KESTREL.

The Python and Cargo exclude patterns follow those package types' storage paths. They are confirmed at deployment by resolving a reserved test name that exists only upstream.

## Artifacts

| Artifact | Kind |
|---|---|
| [The package sources](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/repositories.yaml) and [the OpenTofu root](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/main.tf) that builds them | Real, in this repository |
| [The repository check](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/check.py), [its test of broken setups](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/test_check.py), and [the OpenTofu tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/artifactory/tests/artifactory.tftest.hcl) | Real, in this repository |
| [ASP, Section 3, Secure Coding and Dependency Standards](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#3-secure-coding-and-dependency-standards), version 0.2 | Real, in this repository |
| [Decision CCB-2027-033](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The deployment test resolving a reserved name that exists only upstream, and its failure | Notional, would exist in a live system |

## How It Was Verified

- The repository check confirms each ecosystem names its upstream, hosts, reserved names, and repositories, and that every language the ASP approves has one. It also confirms the firewall's F30 package sources match the hosts the repositories reach, and that every image the runners and Containerfiles use comes from Artifactory. A test proves the check rejects eight broken setups, such as a remote that does not exclude the reserved names.
- The OpenTofu tests confirm, against a mock provider, that every remote excludes the reserved names and fails the build when its upstream is unreachable. They also confirm every local repository takes priority resolution and comes first in its virtual repository, and that Xray indexes every repository.
