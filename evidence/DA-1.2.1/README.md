# DA-1.2.1: Attribute and Policy Schema Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-06-30, on the demo clock |
| Story | [DA-1.2](https://github.com/jessestarkey/Kestrel/issues/965) |
| Issue | [#966](https://github.com/jessestarkey/Kestrel/issues/966) |
| Performed by | Data Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-117](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-16(10) (partial), AC-16(7) (partial) |

## What Was Done

The Data Team wrote the attribute schema the data access policy may use, version 1.0.0, in [`infra/catalog/attributes.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/attributes.yaml). It follows DMP Section 1 and adds two subject attributes the dissemination controls need.

- **Subject attributes.** Team, role, affiliation, citizenship, payload vendor rights, and partner nation. Affiliation and citizenship come from the personnel feeds, which already carry both as account marks. Partner nation waits for the first partner in Phase 3.
- **Resource attributes.** Information type, CUI category, releasability, owning team, payload vendor, provenance, and source feed, each read from one label in the label set.
- **Action and environment attributes.** Five actions, the origin segment from the network telemetry register, and whether the request arrives from a VDI pool.

Each attribute names its permitted values and one authoritative source. Where values come from another register, such as the owning teams, the affiliations, or the network places, the schema points to it rather than copying it. The [renderer](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/render_attributes.py) resolves those references into the policy's copy of the schema, so the two cannot drift.

The schema is versioned. A new attribute or value raises the minor version and a removed or redefined one the major version, and the newest change entry must name the current version. DMP Section 1 states the version, lists every attribute, and sets the change process.

## Artifacts

| Artifact | Kind |
|---|---|
| [The attribute schema](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/attributes.yaml) and [its renderer](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/render_attributes.py) | Real, in this repository |
| [The policy's copy of the schema](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/abac/schema/data.json) | Real, in this repository |
| [The attribute check](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/check_attributes.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/test_check_attributes.py) | Real, in this repository |
| [DMP, Section 1, Data Classification and Access Attributes](https://github.com/jessestarkey/Kestrel/wiki/Data-Management-Plan#1-data-classification-and-access-attributes) | Real, in this repository |
| The identity provider's attribute claims for each account | Notional, would exist in a live system |

## How It Was Verified

- The attribute check confirms every attribute names a source, every feed field it reads is one the personnel feeds send, and every resource attribute reads a label that exists. It also confirms every label is read by some attribute.
- The check confirms DMP Section 1 lists every attribute and states the version, and that the policy reads no attribute outside the schema. Its test proves 12 broken schemas, policies, and plans are rejected.
- The renderer's check confirms the policy's copy matches the schema and the registers it draws from.
