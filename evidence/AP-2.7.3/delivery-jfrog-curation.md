# Delivery: JFrog Curation for KESTREL's Artifactory

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from JFrog would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | JFrog, under KESTREL's self-managed Artifactory subscription |
| Delivered | The Curation entitlement and JFrog Catalog for the self-managed instance (notional) |
| Delivery date | DATE-PENDING |
| Received by | Platform Team, Owen Pritchard |
| Unblocks | AP-2.7.3 |

## What Was Delivered

JFrog added Curation to KESTREL's license, which needs the Enterprise X tier, and connected the instance to JFrog Catalog for package publication dates. The instance already ran Artifactory and Xray at versions Curation supports. The Platform Team then created the kestrel-release-age policy in the Curation settings, as the repository file records it.

## What It Allows KESTREL to Build

- The 14-day quarantine window on every package remote (AP-2.7.3).

## Limits and Open Terms

- Curation reads publication dates from JFrog Catalog, so a version Catalog does not know is judged by Catalog's own rules for unknown packages.
- No Terraform resource sets the policy, so a change is made in the Curation settings and in the repository file in the same change.
