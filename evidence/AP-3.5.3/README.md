# AP-3.5.3: Retest/Closure Verification

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-3.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (ISSM), with the penetration testing provider |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

A finding now closes only when the tester who found it retries the original attack path and the attempt fails. The retest record states what was retried and what happened.

A finding a compensating control closes also needs a granted acceptance, and its retest shows what the control blocks. No finding exists yet, so no retest has run.

## Artifacts

| Artifact | Kind |
|---|---|
| [The penetration testing record](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/pentest.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/check.py) and [test](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/test_check.py) | Real, in this repository |
| [ASP Section 7](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#7-penetration-testing) | Real, in this repository |

## How It Was Verified

- The check fails when a closed finding has no retest, the retest was run by another tester, or the attempt succeeded.
