# DE-3.1.7: Alert Triage and Disposition Procedure

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2030-08-31, on the demo clock |
| Story | [DE-3.1](https://github.com/jessestarkey/Kestrel/issues/1177) |
| Issue | [#2787](https://github.com/jessestarkey/Kestrel/issues/2787) |
| Performed by | Security Team (ISSM) |
| Approved by | Configuration Control Board, [CCB-2027-217](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-6 (partial) |

## What Was Done

SABER 2.0 added this activity after the ATO decision. Most of the procedure was in place by 2028-12-13, in IRP versions 1.7 and 1.10: the time allowed at each severity, the paging route for each, and the criteria that make a finding an incident. The queue's owner and hours and the dispositions an analyst closes a finding with were written on 2030-08-31, in IRP version 1.16.

The Security Team owns the queue. The on-call rotation covers findings that could be severity 1 or 2 at every hour, and the rest in business hours. Each finding closes as an incident, explained, a false positive, or a duplicate.

Kendra Voss, ISSO, outside the work, verified this record against its artifacts on 2030-08-31, reading each cited file and plan section, as standing term A14 requires.

## Artifacts

| Artifact | Kind |
|---|---|
| [The IRP, version 1.16](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan), Section 2 | Real, in this repository |
| [The automation register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/automation.yaml) | Real, in this repository |
