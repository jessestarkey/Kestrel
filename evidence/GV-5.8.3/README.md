# GV-5.8.3: Authorization Package Version Control and Submission Packaging

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2030-05-31, on the demo clock |
| Story | [GV-5.8](https://github.com/jessestarkey/Kestrel/issues/1477) |
| Issue | [#1480](https://github.com/jessestarkey/Kestrel/issues/1480) |
| Performed by | Marcus Oyelaran, ISSM |
| Approved by | Configuration Control Board, [CCB-2027-201](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

The ISSM packaged the reviewed set as PKG-2030-01 and submitted it through eMASS on 2030-04-15, meeting condition C7. The [manifest](pkg-2030-01.yaml) records the submission date and every source file of every artifact with its SHA-256 digest at packaging. Any past submission can therefore be reproduced as the AO received it, from the repository's history at those digests.

Each artifact stays with its owning outcome and keeps changing as the system does. Before submission, the check failed any source whose digest moved after packaging. After submission, it holds the manifest to the digests the package plan recorded instead. The ISSM decided the marking with the PSO. The package is marked CUI, and the PSO confirmed that no combination of its artifacts reveals information above that marking (Notional).

The AO's staff answer on completeness was due by 2030-04-22 and came on 2030-05-06, in the decision on IATT-2028-EXT2. It found the package incomplete on four shortfalls. The AO deferred the ATO decision on 2030-05-31, and the addendum that adds to PKG-2030-01 is due 2030-07-31 under condition C11.

## Artifacts

| Artifact | Kind |
|---|---|
| [The PKG-2030-01 manifest](pkg-2030-01.yaml) | Real, in this repository |
| [The package plan](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/package.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/package.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/test_package.py) | Real, in this repository |
| [The adjudication log](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/adjudication.yaml) | Real, in this repository |
| The eMASS submission and its upload receipts | Notional |

## How It Was Verified

`python tools/authorization/package.py --check` passes, with the manifest matching the recorded digests and the ATO entry under review from 2030-04-15. Its test rejects a manifest digest that differs, a submission after the planned date, and an attestation packaged before the last artifact.
