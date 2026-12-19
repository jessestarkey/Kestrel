# AI-2.1.1: Training Data Source Validation and Trust Boundary Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-2.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Data Team, with the ML Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-10(5) (partial) |

## What Was Done

The feed register is the one source register, so each training feed gained a trust tier and the formats it may deliver rather than a second list. Program data is tier 1, government-furnished prior collection is tier 2, and federated updates from aircraft are tier 3.

The poisoning register sets each tier's prefix in the training zone, the approved formats with their extensions, and the formats that run code when they load, such as pickle and HDF5. Moving a feed to a higher tier needs the ML Team lead and the Data Team lead, through a merge request the Configuration Control Board records.

The ingest gate now refuses a training zone object with no tier, one outside its tier's prefix, one in a restricted format, and one in a format its feed does not list. The annotation source register from Label Integrity Verification still governs who may label.

Items to confirm on a live system:
- The ingest gate's refusals on the first government-furnished delivery, owned by the Data Team, when the training zone is built in Phase 2.

## Artifacts

| Artifact | Kind |
|---|---|
| [The feed register](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/feeds.yaml) | Real, in this repository |
| [The poisoning register](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/poisoning.yaml) | Real, in this repository |
| [The ingest gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/ingest_gate.py) | Real, in this repository |
| The training zone tier prefixes on StorageGRID | Notional, would exist in a live system |

## How It Was Verified

- [The provenance test](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/test_provenance.py) shows the gate admits a program frame under its tier and refuses a wrong prefix, a pickle, an unlisted format, an empty key, and a feed with no tier.
- [The training data check](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/check_training_data.py) holds every feed's tier and formats to the poisoning register, and keeps approved and restricted formats apart. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/test_check_training_data.py) rejects each broken copy of the register.
