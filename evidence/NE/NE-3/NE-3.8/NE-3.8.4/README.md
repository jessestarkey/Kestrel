# NE-3.8.4: Baseline Re-Profiling After Authorized Change

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-05-22, on the demo clock |
| Story | [NE-3.8](https://github.com/jessestarkey/Kestrel/issues/468) |
| Issue | [#472](https://github.com/jessestarkey/Kestrel/issues/472) |
| Performed by | Fleet Operations, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-184](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4(13) (partial) |

## What Was Done

A profile now changes only from an approved CMP change record, never from alert noise. Each re-profiling is a record under `infra/network/ot-reprofiles/`, named for its change record. It lists what the change was expected to add, and what the sensors raised after it. Fleet Operations closes each expected alert in Guardian as "This is a change", which makes Guardian learn that object alone. A change too broad for that, such as a replaced station, returns the zone to learning for at most 14 days.

An object the change record does not explain is never learned. It stays in the record as unexplained, which blocks the re-profiling until the Security Team settles it. Both teams approve every record. The conversation profile follows on its own, since its weekly rebuild includes an hour only once that hour's findings are closed as explained.

No re-profiling has run yet, since neither site has switched to protecting. The first follows the first maintenance window that changes equipment at a protecting site.

Items to confirm on a live system:
- That closing an alert as "This is a change" learns only that alert's objects on each sensor's software version.

## Artifacts

| Artifact | Kind |
|---|---|
| [The re-profiling record template](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-reprofiles/TEMPLATE.yaml) | Real, in this repository |
| [The profile register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-profiles.yaml), re-profiling, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_ot_profiles.py), with its test | Real, in this repository |
| [CMP Section 11](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#11-traffic-inspection-tuning), re-profiling | Real, in this repository |

## How It Was Verified

- The check confirms every record is named for an approved change record and uses an allowed method within 14 days of learning.
- It confirms a record learns only what its change record expected, holds nothing unexplained, and carries both teams' approval.
- Its test accepts a good record and rejects five broken ones, among them an unexpected object learned and a zone left learning for 30 days.
