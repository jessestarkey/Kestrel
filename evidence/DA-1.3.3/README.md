# DA-1.3.3: Provenance Verification at Consumption/Use Points

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-11, on the demo clock |
| Story | [DA-1.3](https://github.com/jessestarkey/Kestrel/issues/972) |
| Issue | [#975](https://github.com/jessestarkey/Kestrel/issues/975) |
| Performed by | Data Team |
| Approved by | Configuration Control Board, [CCB-2027-137](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SR-4(3) (partial) |

## What Was Done

Every point where KESTREL data is read for training, release, transfer, or analysis now checks the record's provenance before use. The DMP already named each point and whether it blocks or flags. This work built the register and the verifier that carry out that table.

- **The register.** [`consumers.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/consumers.yaml) lists six consumption points, the stores each reads, and whether an unverified record blocks or flags. Training snapshots, partner releases, and cross-domain transfers block an unverified record. Analyst workbenches and the report index flag one instead. Federated aggregation will also block, once it arrives in Phase 3.
- **The verifier.** [`verify_use.py`](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/verify_use.py) walks the record's chain in the provenance ledger, from its ingest to its current digest. It admits a record only when the chain starts at an ingest from a registered feed and each step consumes the one before. The last output must match the record's digest, and every entry's signature must verify.
- **The outcome.** A blocking point refuses the record and logs it to the Data Team. A flagging point admits it with a visible mark, since stopping an analyst's read has an availability cost.
- **The grant.** The verifier's principal reads the provenance ledger and holds no other grant.

## Artifacts

| Artifact | Kind |
|---|---|
| [The consumption point register](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/consumers.yaml), [the verifier](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/verify_use.py), and [the register's check](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/check_consumers.py) | Real, in this repository |
| [DMP, Section 2, Provenance and Anomaly Detection](https://github.com/jessestarkey/Kestrel/wiki/Data-Management-Plan#2-provenance-and-anomaly-detection) | Real, in this repository |
| The refusals and flags each consumption point logs | Notional, would exist in a live system |

## How It Was Verified

- The verifier's test signs a real chain with an ECDSA P-384 key and proves twelve cases. A broken link, a foreign feed, a wrong digest, and a bad signature are each refused or flagged as the point requires.
- The register check confirms the training, partner, transfer, and federated points block, and that the register matches the DMP's table. Its test proves that the check rejects nine broken copies of the register.
