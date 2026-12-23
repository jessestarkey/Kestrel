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

## Artifacts

| Artifact | Kind |
|---|---|
| [The adjudication log](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/adjudication.yaml) | Real, in this repository |
| [The check and page writer](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/package.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/test_package.py) | Real, in this repository |
| [The Authorization to Operate page](https://github.com/jessestarkey/Kestrel/wiki/Authorization-to-Operate), Section 2 | Real, in this repository |
| The AO's review and decision in eMASS | Notional, after submission |

## How It Was Verified

The check passes on the committed log. Its test rejects an unknown status, a determined decision with no terms, and an RFI answered with no answer filed. It also rejects an RFI open past five days, an interim authorization to test that differs from its record, and an ATO entry under review while the package is unsubmitted. An inherited acceptance of an unleveraged provider is rejected too.
