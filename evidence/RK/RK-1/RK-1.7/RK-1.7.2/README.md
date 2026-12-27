# RK-1.7.2: RAR Review and Validation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2030-05-31, on the demo clock |
| Story | [RK-1.7](https://github.com/jessestarkey/Kestrel/issues/1530) |
| Issue | [#1532](https://github.com/jessestarkey/Kestrel/issues/1532) |
| Performed by | Marcus Oyelaran, ISSM, with Jordan Ellery, PMO ISSE, and the risk owners |
| Approved by | Configuration Control Board, [CCB-2027-201](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-3 (partial) |

## What Was Done

The SCA sent the draft on 2030-02-24, and the ISSM, the PMO ISSE, and the risk owners returned their review on 2030-03-03. They checked traceability both ways, the scoring against the charter's methodology, and the compensating controls the report assumes. Each stated risk traces to its sources, every SAR finding sits in a stated risk, and every score falls in its band.

The report assumes two gates hold, so the review named both in the register entry for AGG-2. The response of 2030-03-10 corrects one fact, that POAM-2028-006 closed on 2029-03-30. It also explains why two of the report's risks merged into existing entries. Neither point changes a score.

## Artifacts

| Artifact | Kind |
|---|---|
| [The program's review of RAR-2029-01](response-rar-2029-01.md) | Real, in this repository |
| [The deliveries register](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/deliveries.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/intake.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/test_intake.py) | Real, in this repository |
| The reviewers' marked draft in eMASS | Notional |

## How It Was Verified

The intake check holds the traceability rules by rule, and its test rejects a stated risk with no source, a finding in no stated risk, and an entry scored differently from the report.
