# RC-3.2.2: Recovery Procedure Validation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-08-05, on the demo clock |
| Story | [RC-3.2](https://github.com/jessestarkey/Kestrel/issues/1325) |
| Issue | [#1327](https://github.com/jessestarkey/Kestrel/issues/1327) |
| Performed by | Platform Team, with Fleet Operations for fleet captures |
| Approved by | Configuration Control Board, [CCB-2027-129](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CP-9(2), CP-4 (partial) |

## What Was Done

Each quarter's restores are now recorded in one file per quarter, which the check holds to the strategy. Every sampled system must be restored by its named procedure, in an isolated environment, by someone other than the procedure's author. Each restore records its elapsed time and data lost, which must match its measurement in the objective validation register. Each step taken outside the procedure must name the defect raised against it.

The first quarter opens on 2028-10-01, so no record exists yet. The check and its test prove the rules on a sample record.

## Artifacts

| Artifact | Kind |
|---|---|
| [The restore test check](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/check_restore_tests.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/test_check_restore_tests.py) | Real, in this repository |
| [`objective-validation.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/objective-validation.yaml) | Real, in this repository |
| Each quarter's restore record | Notional, none yet run |

## How It Was Verified

- A good sample record passes.
- Six broken records are rejected. They include a sampled system left unrestored, a restore by its own author, a restore into production, and an improvised step with no defect.
