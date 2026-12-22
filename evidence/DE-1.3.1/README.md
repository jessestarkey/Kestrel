# DE-1.3.1: Security Telemetry Centralization

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DE-1.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4(16) (partial) |

## What Was Done

Every telemetry source already lands in Splunk Enterprise Security through the source register, so this work made those sources comparable. The correlation register names the four kinds of entity a rule joins on: account, host, address, and cloud resource. For each it lists the fields sources write it in and the forms a name takes.

Enterprise Security's asset and identity lookups map every form to one entity. The renderer now writes the asset lookup from the inventory hosts and network segments, and the identity lookup from the non-person entities and break-glass accounts. A nightly report writes the people from the directory, joining each account's user principal name, sAMAccountName, down-level name, and mail address.

Each lookup must be registered on Enterprise Security's Identity Management page. That is confirmed on a live system and at each quarterly configuration review.

## Artifacts

| Artifact | Kind |
|---|---|
| [The correlation register](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/correlation.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/check_correlation.py), with its test | Real, in this repository |
| [The renderer](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/render.py), which writes `kestrel_es_assets` and `kestrel_es_identities` | Real, in this repository |
| [The directory identity report](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/reports/es-identities.yaml) | Real, in this repository |
| The lookups registered on the Identity Management page | Notional, confirmed on a live system |
| [CMP Section 11](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#11-traffic-inspection-tuning) | Real, in this repository |

## How It Was Verified

- The check confirms each entity kind resolves through a lookup the renderer writes or a report produces, and its test rejects a lookup nothing writes.
- The rendered apps match the YAML, and the views check confirms every lookup a report reads is defined.
