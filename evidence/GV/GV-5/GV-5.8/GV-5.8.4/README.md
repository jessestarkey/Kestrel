# GV-5.8.4: Package Accuracy Attestation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2030-05-31, on the demo clock |
| Story | [GV-5.8](https://github.com/jessestarkey/Kestrel/issues/1477) |
| Issue | [#1481](https://github.com/jessestarkey/Kestrel/issues/1481) |
| Performed by | Jordan Ellery, PMO ISSE |
| Approved by | Configuration Control Board, [CCB-2027-201](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

The PMO ISSE signed the [Package Accuracy Attestation](attestation.md) on 2030-04-14, after the last artifact was packaged on 2030-04-10 and the review closed on 2030-04-13. It asserts that KESTREL was built to its approved design and that the package is complete and current, and it ties each assertion to an artifact. It discloses the five known gaps with the date each will close.

The attestation records what the program asserts, and the SAR records what the assessor found. Where they differ, the attestation says so. GAP-2030-03 names the SCTM rows the SAR found overstated and asks the AO to read them as planned.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Package Accuracy Attestation](attestation.md) | Real, in this repository |
| [The package plan](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/package.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/package.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/test_package.py) | Real, in this repository |
| The signed attestation in eMASS | Notional |

## How It Was Verified

`python tools/authorization/package.py --check` fails unless the attestation was packaged after every other artifact and names every known gap. Its test rejects both faults.
