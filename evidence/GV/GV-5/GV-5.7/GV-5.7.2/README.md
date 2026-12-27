# GV-5.7.2: AO Risk Determination and Adjudication Tracking

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [GV-5.7](https://github.com/jessestarkey/Kestrel/issues/1472) |
| Issue | [#1474](https://github.com/jessestarkey/Kestrel/issues/1474) |
| Performed by | Security Team (ISSM) |
| Approved by | Configuration Control Board, [CCB-2027-167](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CA-6 (partial) |

## What Was Done

An adjudication log now tracks each authorization decision from submission to a recorded determination. It logs each request for information from the AO or the SCA with its answer, and the answer is due within five days. Once a decision is determined, the log records its type, duration, terms, inherited acceptances, and residual risk acceptances.

The interim authorization to test is entered as determined, pointing to its record rather than copying its terms, and a check holds the two in step. The ATO decision is entered as not submitted, expecting 2029-06-30. No ATO determination is recorded, since the assessment runs until 2029-05-31.

The package went to the AO on 2030-04-15, and the government AO deferred the ATO decision on 2030-05-31. [Its decision](decision-ato-pkg-2030-01.md) is filed here unchanged, with its YAML beside it. The log now holds a deferred state, with the addendum due 2030-07-31 and the decision expected by 2030-08-30. The check fails a deferral with no record, or an addendum due after that date.

The government AO decided on 2030-08-30, as ATO-2030, and authorized KESTREL to operate with conditions to 2031-08-31. [Its decision](decision-ato-2030.md) is filed here unchanged, with its YAML beside it, and [the record of its entry](ato-2030-recorded.md) shows where each term went. The log holds ATO-2030 as determined, with its terms in a new authorization record. A check holds that record to the decision, to the log, and to the end of the interim authorization the decision closed.

## Artifacts

| Artifact | Kind |
|---|---|
| [The adjudication log](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/adjudication.yaml) | Real, in this repository |
| [The check and page writer](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/package.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/test_package.py) | Real, in this repository |
| [The Authorization to Operate page](https://github.com/jessestarkey/Kestrel/wiki/Authorization-to-Operate), Section 2 | Real, in this repository |
| [The AO's decision of 2030-05-31 on ATO-2029](decision-ato-pkg-2030-01.md), as delivered | Real, in this repository |
| [The AO's ATO decision of 2030-08-30, ATO-2030](decision-ato-2030.md), as delivered, and [its entry](ato-2030-recorded.md) | Real, in this repository |
| [The authorization record](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/ato.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/check_ato.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/test_check_ato.py) | Real, in this repository |
| The AO's review and decision in eMASS | Notional, after submission |

## How It Was Verified

The check passes on the committed log. Its test rejects an unknown status, a determined decision with no terms, and an RFI answered with no answer filed. It also rejects an RFI open past five days, an interim authorization to test that differs from its record, and an ATO entry under review while the package is unsubmitted. An inherited acceptance of an unleveraged provider is rejected too.
