# AP-4.7.1: Application Registration in Authoritative Inventory

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-10, on the demo clock |
| Story | [AP-4.7](https://github.com/jessestarkey/Kestrel/issues/641) |
| Issue | [#642](https://github.com/jessestarkey/Kestrel/issues/642) |
| Performed by | Platform Team, with IT Operations for the inventory |
| Approved by | Configuration Control Board |
| Controls supported | CM-8 (partial) and CM-8(1) (partial), for applications as inventoried components |

## What Was Done

Applications and models now have their own object types in the Jira Service Management Assets inventory, beside hosts and cloud resources. First-party and third-party records sit together. Intake opens the record for software the program builds, and the record stays in development until a release. A new release job reads the record before the release key signs anything. It refuses an application with no record, a proposed one, or a retired one. A release that passes is marked fielded, with its version, environment, endpoints, repository, commit, and image digest. Seven first-party applications are in development, and eleven third-party products are fielded.

## Artifacts

| Artifact | Kind |
|---|---|
| [The application and model inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/applications.yaml) | Real, in this repository |
| [The Assets schema](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/assets-schema.yaml) | Real, in this repository |
| [The release registration job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/inventory-registration.gitlab-ci.yml) and [its script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/register_release.py) | Real, in this repository |
| [ASP version 1.8](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#5-release-risk-and-registry-hygiene), Sections 1 and 5 | Real, in this repository |
| The Application and Model records in Assets, and the inventory account token in Key Vault | Notional, would exist in a live system |

## How It Was Verified

- The inventory check fails if an approved request for custom-developed code has no first-party record. It also fails if an approved request is still proposed, or a fielded application lacks any fact its release writes. Its test edits 18 copies of the inventory, and each fails for its own reason.
- The release script's test refuses seven bad releases, including no record, a proposed or retired record, a third-party product, and an image not in Artifactory by digest. It fields a valid release without touching owner, criticality, or classification.
- The workload identity check confirms only the release runner may read the inventory token.
