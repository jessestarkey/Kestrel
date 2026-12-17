# DA-1.3.1: Data Source/Origin Tracking

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-06-30, on the demo clock |
| Story | [DA-1.3](https://github.com/jessestarkey/Kestrel/issues/972) |
| Issue | [#973](https://github.com/jessestarkey/Kestrel/issues/973) |
| Performed by | Data Team |
| Approved by | Configuration Control Board, [CCB-2027-117](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SR-4 (partial) |

## What Was Done

The Data Team registered every feed KESTREL ingests in the [source register](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/feeds.yaml). Each entry names the feed's owner, its flow, how it is transferred, the basis that authorizes it, the stores it may land in, and the CCSD rows it may carry.

| Feed | Flow | Status |
|---|---|---|
| Prior collection, on encrypted government media | F28 | Active |
| Records a zone's owner releases for training | F18 | Active |
| Aircraft sensor recordings | F3 | Planned, Phase 3 |
| Federated model updates | F3 | Planned, Phase 3 |
| Analyst reports and corrections | F8 | Planned, Phase 2 |
| IL6 releases at IL5 | F13 | Planned, Phase 2 |

Every ingest job, the media intake station's included, now asks the [ingest gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/ingest_gate.py) before it writes an object. The job writes the feed's id as a new `kestrel-source` label. The gate refuses an object from an unregistered or planned feed, one bound for a store its feed may not reach, and one whose row the feed or the store may not carry. Each admitted object gets its provenance event for the ledger. A planned feed becomes active only through a merge request the Data Team lead approves.

The label set and the attribute schema both gained the source feed, so the access policy can read it too. DMP Section 2 describes the register and the gate.

## Artifacts

| Artifact | Kind |
|---|---|
| [The source register](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/feeds.yaml) and [the ingest gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/ingest_gate.py) | Real, in this repository |
| [The label set](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/labels.yaml) | Real, in this repository |
| [The feed check](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/check_feeds.py), [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/test_check_feeds.py), and [the provenance test](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/test_provenance.py) | Real, in this repository |
| [DMP, Section 2, Provenance and Anomaly Detection](https://github.com/jessestarkey/Kestrel/wiki/Data-Management-Plan#2-provenance-and-anomaly-detection) | Real, in this repository |
| The intake station's gate decisions for each file of prior collection | Notional, would exist in a live system |

## How It Was Verified

- The feed check confirms every feed names its owner, a flow in the system description, its basis, and stores in the store register. It confirms every row a feed carries is one its stores may hold, and every ingest store has a feed.
- The check confirms DMP Section 2 names the register and each active feed. Its test proves 17 broken registers and ledgers are rejected.
- The provenance test proves the gate refuses an unregistered feed, a planned feed, a wrong store, a wrong row, and a missing label.
