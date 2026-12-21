# RS-3.5.1: Spillage Identification and Scope Determination

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-12-13, on the demo clock |
| Story | [RS-3.5](https://github.com/jessestarkey/Kestrel/issues/1268) |
| Issue | [#1269](https://github.com/jessestarkey/Kestrel/issues/1269) |
| Performed by | Security Team (ISSM), with the owning teams |
| Approved by | Configuration Control Board, [CCB-2027-156](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-9 |

## What Was Done

The spillage register maps every place a copy of spilled content can travel. It groups the data catalog's stores into nine copy classes, from the data lake zones to training snapshots, models, onboard models, index entries, logs, collaboration platforms, endpoint caches, and backups. Every store in the catalog belongs to one class, or is excluded with the reason no spilled content can reach it, such as the HSMs. Each class names its owning team and how its copies are traced.

Each class also names the classes a copy flows into. `spill_trace.py` walks those links from where the spill landed and prints the scoping worksheet the ISSM works through. For a spill in training data, it calls the existing lineage tool to list every model version trained on an affected record, including models derived through a base model. The CSSP's retained telemetry and the IL6 enclave's copies are listed as outside the boundary, with their owners.

IRP Section 6 now describes scoping, and says it assumes the highest classification the finder reported until the original classification authority decides.

## Artifacts

| Artifact | Kind |
|---|---|
| [The spillage register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/spillage.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/check_spillage.py), with its test | Real, in this repository |
| [The scoping tool](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/spill_trace.py), with its test | Real, in this repository |
| [IRP, Section 6](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#6-classified-data-spillage-notification) | Real, in this repository |

## How It Was Verified

- The check confirms every store in the data catalog is in one copy class only or excluded with a reason, and every link and arrival names a real class.
- The tool's test confirms a data lake spill reaches all nine classes, a prompt spill never reaches the data lake, and an unknown store is refused.
- It confirms the lineage step lists a model trained on the affected record and a model derived from it, and none for a clean record.
