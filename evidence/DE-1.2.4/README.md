# DE-1.2.4: Detection Efficacy Findings and Remediation Tracking

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-12-28, on the demo clock |
| Story | [DE-1.2](https://github.com/jessestarkey/Kestrel/issues/1089) |
| Issue | [#1093](https://github.com/jessestarkey/Kestrel/issues/1093) |
| Performed by | Security Team detection engineers |
| Approved by | [CCB-2027-191](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CA-8(2) (full) |

## What Was Done

Each missed or late detection becomes a finding in the emulation record and a ticket in the detection backlog. A finding carries its run, assessment, technique, owner, cause, and due date. A miss of a technique the coverage statement calls covered is due in 30 days, since the statement claims coverage KESTREL lacks, and every other miss or late alert is due in 90. A miss of a technique an open coverage gap already holds is recorded against that gap rather than as a new finding.

The first finding, DEF-0001, came from BAS-0001. The T1070 scenario truncated the secure and messages logs on the test point, and nothing fired, because Host audit log cleared watched only the forwarder settings on RHEL. The linux_audit_rules role now watches both logs for any open for writing, and the rule raises one by any program other than rsyslog or logrotate. The re-run BAS-0002 fired the rule, and the finding closed on it. The coverage statement now marks T1070 demonstrated, with that run as its record.

## Artifacts

| Artifact | Kind |
|---|---|
| [The emulation record's findings](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/emulation.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/check_emulation.py), with its test | Real, in this repository |
| [The new audit watches](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/linux_audit_rules/defaults/main.yml) and [the changed rule](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/host-logging.yaml) | Real, in this repository |
| [The coverage statement](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/coverage.yaml), with T1070 demonstrated | Real, in this repository |
| [CMP Section 11](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan), Detection findings | Real, in this repository |
| DETECT-41 in the detection backlog | Notional |

## How It Was Verified

- `check_emulation.py` rule (8) holds each finding to its run, its period, and its closure. Its test rejects a finding with no cause, a wrong due date, an overdue open finding, a finding on a technique an open gap holds, and a closure on anything but a re-run.
- Rule (9) fails a demonstrated technique whose record is not one of this file's runs.
- `check_coverage.py` accepts T1070 as demonstrated because its record exists under evidence/.
- The host logging Ansible test confirms every KESTREL audit rule renders and carries a kestrel_ key.
