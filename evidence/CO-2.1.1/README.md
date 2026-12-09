# CO-2.1.1: ConMon Development and Authoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-27, on the demo clock |
| Story | [CO-2.1](https://github.com/jessestarkey/Kestrel/issues/1580) |
| Issue | [#1581](https://github.com/jessestarkey/Kestrel/issues/1581) |
| Performed by | KESTREL ISSM, with the Platform Team and the Security Team |
| Approved by | The AO, under CCB-2027-049 |
| Controls supported | CA-1 (partial), CA-7 (partial), and PM-31 (partial) |

## What Was Done

The Continuous Monitoring Plan names 36 metrics, each with the decision its threshold triggers and the owner who makes it. It sets how often each check runs and how often each control family is assessed, who receives security status and how often, and the procedures monitoring and assessment follow. The plan was drafted in 2026, before the build began, so the ISSM rechecked it against the current SIP, CCSD, and SCTM before submission.

The recheck found four problems, and version 1.0 corrects them. The tailoring action 3 metric still used the 2027-07-31 date that CCB-2027-019 had moved to 2028-12-31. Seven metrics started in a different phase from the outcome that produces them. The plan also left Phase 1 checks without a scheduler, since the outcome it named is built in Phase 2, and its source versions were stale.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Continuous Monitoring Plan](https://github.com/jessestarkey/Kestrel/wiki/Continuous-Monitoring-Plan), version 1.0, the interim plan | Real, in this repository |
| [The plan check](https://github.com/jessestarkey/Kestrel/blob/main/tools/conmon/check.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/conmon/test_check.py) | Real, in this repository |
| [Decision CCB-2027-049](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |

## How It Was Verified

- The plan check confirms every metric starts in its producing outcome's phase, and every frequency is precise enough to schedule from. It also confirms every SCTM family has an assessment tier, the reporting triggers name the CCSD's High rows and no others, and the tailoring action 3 metric uses the CCSD's date. Its test proves it rejects eight kinds of drift. Both run in the Validate infrastructure workflow on every change.
- Run against draft 0.1, the check reported the stale date and the seven phase mismatches and nothing else, and version 1.0 passes it.
