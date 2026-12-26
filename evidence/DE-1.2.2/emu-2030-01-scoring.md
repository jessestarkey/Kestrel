# DE-1.2.2 EMU-2030-01: The Campaign Scored Against KESTREL's Own Telemetry

> **Notional system.** KESTREL is fictional. This record shows how a program scores an adversary emulation campaign from the provider's execution log. The telemetry results are Notional.

| Field | Value |
|---|---|
| Campaign | EMU-2030-01, emulating TA-01, from 2030-05-04 to 2030-05-22 |
| Execution log | [The provider's answer of 2030-06-26](delivery-provider-2030-06.md), 21 days after its due date of 2030-06-05 |
| Report | Not delivered. The provider promises it by 2030-07-10 |
| Scored | 2030-06-28, on the demo clock |
| Scored by | Security Team detection engineers, reviewed by Marcus Oyelaran, ISSM |
| Procedure | [`emulation.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/emulation.yaml), with the coverage statement in [`coverage.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/coverage.yaml) |
| Result | One technique detected and two missed, with findings DEF-0002 and DEF-0003 |

## How the Campaign Was Scored

A campaign is scored the way a platform run is, by technique, against what the coverage statement says should fire. A technique counts as detected when one of its named detections raised an alert within 60 minutes of the logged start. An alert after that counts as late, and no alert counts as a miss.

The scoring script, `tools/pentest/score.py`, does not apply as written. It matches each alert to a test point, while the campaign ran on a consenting engineer's VDI session and in Entra ID. The engineers therefore applied the same rule by hand to the Splunk notable events and native alerts for that account over the window. Every record was still searchable, since Splunk keeps 12 months searchable and the earliest action was 52 days old.

## The Three Techniques

| Technique | Logged start | Expected to fire | What KESTREL's telemetry shows | Result |
|---|---|---|---|---|
| T1566.001 | 2030-05-05 09:12Z | Not listed in the coverage statement when the campaign ran | The endpoint records show the document opened at 09:40Z and the browser reaching the capture page a minute later. No alert fired | Missed, DEF-0002 |
| T1078 | 2030-05-07 14:36Z | entra-id-protection, defender-identity, and two Splunk rules | Entra ID Protection raised an unfamiliar sign-in on the account at 14:47Z, 11 minutes after the start. The analyst reset the password at 2030-05-08 08:05Z | Detected |
| T1550.001 | 2030-05-07 14:52Z | entra-id-protection and the Application consent granted rule | The consent's audit record is in the azure index, but no notable event or native alert fired on it, or on the token use through 2030-05-21 | Missed, DEF-0003 |

The provider could not tell whether a detection or a routine reset ended the harvested password. The telemetry settles that question: the reset followed the unfamiliar sign-in alert. However, the reset came about 17 hours after the alert, and nobody revoked the consent or the tokens. The ISSM carries that gap into the IRP's lessons learned as a response question, since the detection itself fired in time.

## The Findings

Each miss becomes a finding in the detection backlog, under DE-1.2.4. Both techniques stand as partial in the coverage statement, so each takes the 90-day period.

| Finding | Technique | Cause | Due |
|---|---|---|---|
| DEF-0002 | T1566.001 | No mail record reaches Splunk. The capture page's domain was neither blocked by category nor newly registered, so neither web protection rule fired | 2030-09-26 |
| DEF-0003 | T1550.001 | Under diagnosis. The consent record is on file, yet the consent rule raised nothing, and the user consent itself contradicts the tenant baseline, which allows none | 2030-09-26 |

DEF-0003 carries a second question beyond the rule. The tenant baseline sets no user consent policy, so a user should not have been able to consent at all. The Platform Team compares the live consent setting with `infra/identity/tenant-baseline.yaml` by 2030-07-31, and the finding records the result.

## The Coverage Statement

T1566.001 had no entry in the coverage statement, although TA-01 in the threat landscape lists it. The Security Team added it on 2030-06-30 as partial, raised only through the two web protection rules on a lure's link, with the threat landscape as the source that names it. That review moved the counts to 15 covered, 45 partial, and 11 uncovered. T1078 stays asserted rather than demonstrated, since the coverage check accepts only a platform run as a demonstration.

## What Waits on the Provider

The provider's campaign report is promised by 2030-07-10. When it arrives, the engineers compare its account with this scoring and record any difference. Each finding closes only on a re-run that executes its technique and fires in time.
