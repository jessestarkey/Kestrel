# RS-2.2.2: Investigative Log Query and Collection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RS-2.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-12(3) (full), IR-4 (partial) |

## What Was Done

The investigation register holds query sets for seven kinds of entity: account, host, cloud resource, container, data store, AI, and address. render.py writes each query as a search macro that takes the entity, so responders run the same query from any search bar.

A result set that a finding or decision rests on is exported with its search text and job ID to the incident's folder in the evidence store. Its SHA-256 hash and the analyst's name go on the incident record, and the job is kept for 30 days.

The register also lists how each component class raises its logging for an incident. The owner applies the raise within 60 minutes and returns it to baseline at closure. A raise on a fleet or ground segment system goes to the vendor through Fleet Operations, who must concur.

Items to confirm on a live system:
- That the incident record's closure validator refuses a record with an open logging raise, owned by the Security Team, at the first incident with a raise.
- The incident audit group policy and the hardening role's incident auditd rules, owned by the Platform Team, at the next hardening release.

## Artifacts

| Artifact | Kind |
|---|---|
| [The investigation register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/investigation.yaml) | Real, in this repository |
| The rendered macros, written by [views.py](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/views.py) | Real, in this repository |
| [The investigation check](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/check_investigation.py) and its test | Real, in this repository |
| Preserved result sets in the evidence store | Notional, would exist in a live system |

## How It Was Verified

- The investigation check confirms every query takes the entity and searches defined indexes, and that preservation keeps the search text, job ID, and hash on the record.
- It also confirms every logging raise names its owner and baseline, is made within 60 minutes, and returns at closure. Its test rejects each of those broken.
