# AP-4.7.2: Inventory Record Enrichment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-10, on the demo clock |
| Story | [AP-4.7](https://github.com/jessestarkey/Kestrel/issues/641) |
| Issue | [#643](https://github.com/jessestarkey/Kestrel/issues/643) |
| Performed by | Platform Team, with each owning team |
| Approved by | Configuration Control Board |
| Controls supported | None of its own. It supplies the owner, criticality, and classification CM-8 records |

## What Was Done

Every application and model record names its owning team, its product owner, its criticality, and its classification. Each value comes from the tagging framework, so the inventory and the cloud tags use one taxonomy. Third-party records used mission words for criticality, which now become the framework's tiers. The Identity and Network teams were added to the owner tag, since they own products and had no value. Each record also names what its criticality rests on, a cloud segment or a system in the backup coverage baseline, and is never a lower tier. One product, Ansible Automation Platform, states its own basis instead. A release never writes these values.

## Artifacts

| Artifact | Kind |
|---|---|
| [The application and model inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/applications.yaml) | Real, in this repository |
| [The tagging framework](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/tagging.yaml) | Real, in this repository |
| [The backup coverage baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/coverage.yaml) | Real, in this repository |
| The enriched records in Assets | Notional, would exist in a live system |

## How It Was Verified

- The inventory check fails on an owner, criticality, or classification the tagging framework does not allow. It also fails on criticality lower than the segment or system a record names, or a record that names no basis.
- The tagging check still passes with the two new owner values.
