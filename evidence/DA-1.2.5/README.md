# DA-1.2.5: Clearance, Compartment, and Need-to-Know Attribute Integration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DA-1.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Data Team, with the PSO |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-3(13) (partial) |

## What Was Done

KESTREL holds no classified information, so it has no clearance level or compartment to read. The Data Team mapped each idea to what KESTREL does have.

- **Clearance.** A new access eligibility attribute, from the PSO's access record, with three values: eligible, suspended, and withdrawn. The policy denies every request from a subject who is not eligible. The [attribute schema](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/attributes.yaml) is now version 1.1.0.
- **Compartments.** Payload vendor rights, already in the schema, which follow each person's signed vendor agreements.
- **Need-to-know.** The team attribute, already in the schema.

The [feed register](https://github.com/jessestarkey/Kestrel/blob/main/infra/access/attribute-feeds.yaml) names each subject attribute's source, field, and events. A suspension, withdrawal, debriefing, or ended agreement withdraws the attribute within four hours, and the feed reconciles daily. An attribute missing from the source counts as withdrawn. A feed that would withdraw more than a tenth of its holders at once halts for review. The PSO's feed is recorded as a [delivery](https://github.com/jessestarkey/Kestrel/blob/main/evidence/DA-1.2.5/delivery-pso-access-feed.md).

## Artifacts

| Artifact | Kind |
|---|---|
| [The attribute schema, version 1.1.0](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/attributes.yaml) | Real, in this repository |
| [The attribute feed register](https://github.com/jessestarkey/Kestrel/blob/main/infra/access/attribute-feeds.yaml) | Real, in this repository |
| [The feed extraction](https://github.com/jessestarkey/Kestrel/blob/main/infra/access/attribute_sync.py) | Real, in this repository |
| [The PSO access feed delivery](https://github.com/jessestarkey/Kestrel/blob/main/evidence/DA-1.2.5/delivery-pso-access-feed.md) | Real, in this repository |
| The PSO's access record and the feed's daily runs | Notional, would exist in a live system |

## How It Was Verified

- The attribute check confirms DMP Section 1 lists access eligibility and states version 1.1.0. Its 12 broken cases are rejected.
- The feed [test](https://github.com/jessestarkey/Kestrel/blob/main/infra/access/test_attribute_sync.py) confirms each event withdraws the attribute, an absent attribute counts as withdrawn, and a mass withdrawal halts.
- The access check confirms every subject attribute has a feed within four hours, and that no feed's extension attribute collides with one the identity registers already use.
- The policy tests deny a suspended subject, a withdrawn subject, and a subject with no eligibility record.
