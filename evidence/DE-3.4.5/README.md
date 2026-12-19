# DE-3.4.5: Time Drift Monitoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DE-3.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-45(1) (full), AU-12(1) (partial) |

## What Was Done

KESTREL now measures every host's clock offset and alerts the Platform Team when it passes the tolerance. The tolerance is 500 ms, recorded with its basis in the time register and CMP Section 15. The closest-spaced events KESTREL correlates, such as a sign-in and the action it enables, are often under a second apart. Two hosts each within half a second of the servers differ by at most a second.

Each side measures its own drift. First, chrony on every RHEL host now logs each clock update to its tracking log, whose seventh column is the clock's offset in seconds, and Splunk's forwarders read it. Second, the time_sync role installs an offset probe on every Windows host. A scheduled task runs it every 15 minutes, and it measures against both servers with w32tm's strip chart and writes JSON lines that Splunk reads. Third, cloud workloads keep the provider's time, which KESTREL cannot probe. A cloud record stamped more than a second after Splunk indexed it came from a fast clock, and that raises a finding.

Four detections watch the results. A RHEL or Windows host beyond 500 ms, or one that cannot reach a server, raises a Medium finding for the Platform Team member on operations duty. A host silent for 48 hours raises a Low one, and the interval outlasts chrony's longest polling interval of about 18 hours.

The chrony documentation gives the tracking log's columns, with the offset in the seventh. Microsoft documents w32tm's strip chart, its sample count, and its data-only output. The data-only line's exact layout is not documented, so the probe parses the offset with a pattern that is confirmed on a live host.

Items to confirm on a live system:
- The w32tm data-only line, on a Windows Server 2022 host.
- That the PVWA hosts, which the Windows source forwards but the time_sync play does not set, follow the domain hierarchy.

## Artifacts

| Artifact | Kind |
|---|---|
| [The time register's drift section](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/time.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_time.py) with its test | Real, in this repository |
| [The drift detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/time.yaml) | Real, in this repository |
| [chrony's configuration](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/time_sync/templates/chrony.conf.j2), [the Windows offset probe](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/time_sync/templates/time-offset.ps1.j2), and [its scheduled task](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/time_sync/tasks/windows.yml) | Real, in this repository |
| [The source register's new inputs](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml) | Real, in this repository |
| [CMP, Section 15, Audit and Accountability Procedures](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#15-audit-and-accountability-procedures) | Real, in this repository |
| Offset measurements from every host | Notional, would exist in a live system |

## How It Was Verified

- The time check confirms the tolerance is at most 500 ms, the silence interval outlasts chrony's polling, chrony logs its tracking where Splunk reads it, both host sources read their files, and each drift detection uses the register's values.
- Its test rejects a tolerance of 2,000 ms, a 12-hour silence interval, a tracking log Splunk does not read, and a cloud tolerance the detection does not use. The time_sync playbook test confirms chrony's logging and the probe's servers and output path.
