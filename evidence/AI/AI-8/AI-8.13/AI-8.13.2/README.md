# AI-8.13.2: Air-Gapped Integrity Verification at Load Time

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-29, on the demo clock |
| Story | [AI-8.13](https://github.com/jessestarkey/Kestrel/issues/918) |
| Issue | [#920](https://github.com/jessestarkey/Kestrel/issues/920) |
| Performed by | Fleet Operations, with the ML Team |
| Approved by | Configuration Control Board, [CCB-2027-139](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-7(6) (partial) |

## What Was Done

The package script's verify command runs at the destination before the serving stack loads any member, and at every load. It verifies each signature the destination requires against the key pinned at import, then every digest, and refuses rather than warns. A missing pin, a pin past its rotate-by date, or a file missing, added, changed, or linked refuses the load.

The register pins the keys for the spare station and the spare aircraft, each with an approver and a rotate-by date set at import. A check fails a pin due within 60 days with no re-pin scheduled, so expiry never stops a load unannounced.

Items to confirm on a live system:
- The pinned keys' import records and dates at the spare station and the spare aircraft, owned by Fleet Operations, at the Phase 2 spares trial.

## Artifacts

| Artifact | Kind |
|---|---|
| [The package script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/offline_package.py) | Real, in this repository |
| [The pins in the register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/model-integrity.yaml) | Real, in this repository |
| The key import records at the spares | Notional, would exist in a live system |

## How It Was Verified

- [The package test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_offline_package.py) refuses a changed weights file, an added or removed file, a missing fleet signature, a signature by another key, an edited manifest, and a package without its certification record. It also refuses everything when the fleet key is not pinned, and after a pin's rotate-by date. Cosign itself is stood in for by a test verifier and is confirmed on the spares.
- The model integrity check fails a spare destination with no pin for a key it requires, and a pin due within 60 days.
