# DI-4.8.7: Exception and Risk Acceptance Workflow

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-05-12, on the demo clock |
| Story | [DI-4.8](https://github.com/jessestarkey/Kestrel/issues/263) |
| Issue | [#270](https://github.com/jessestarkey/Kestrel/issues/270) |
| Performed by | Security Team, with the ISSM |
| Approved by | Configuration Control Board, [CCB-2027-103](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-7 (partial) |

## What Was Done

VPMP Section 5 now sends every missed deadline to the Risk Acceptance Process, with the finding's ticket as the source and Vulnerability as its kind. A missed deadline has no second approval path. The release pipeline's threshold overrides use the same process, so one authority decides every residual vulnerability KESTREL carries.

An exception register ties each covered finding to its acceptance and its POA&M item. It decides nothing itself, and the compliance report reads it to show which past-due findings are covered. A check reads each acceptance through the risk register's in_force function. It fails if the acceptance is not granted and unexpired, is not a Vulnerability acceptance for the same ticket, or if the exception was requested after its deadline.

Review dates follow Section 5: within 90 days for a High or Very High residual risk, and 180 days otherwise, never after the acceptance expires. No deadline has needed an exception yet, so the register is empty. The test proves the rules against a sample exception and a sample acceptance.

## Artifacts

| Artifact | Kind |
|---|---|
| [The exception register](https://github.com/jessestarkey/Kestrel/blob/main/infra/vpmp/exceptions.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/vpmp/check_records.py) and its test | Real, in this repository |
| [VPMP Section 5](https://github.com/jessestarkey/Kestrel/wiki/Vulnerability-and-Patch-Management-Plan#5-exception-and-risk-acceptance) | Real, in this repository |
| [The Risk Acceptance Process](https://github.com/jessestarkey/Kestrel/wiki/Risk-Acceptance-Process) | Real, in this repository |

## How It Was Verified

The record check passes on the empty register, and its test accepts a sound sample and rejects seven broken exceptions. The VPMP check still confirms Section 5 leaves acceptance authority to the risk charter's table.
