# RS-1.6.1: Regulatory/AO Incident Reporting Workflow and Timelines

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RS-1.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (ISSM) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-6 (partial) |

## What Was Done

Every reporting obligation KESTREL carries is now in a register, one entry for each row of IRP Section 3's table. Each names its authority, trigger, deadline, reporter, approver, template, and channel. The AO is told within 1 hour for severity 1 and 4 hours for severity 2, and severities 3 and 4 go in the monthly report. The CSSP is notified at declaration and reports up the DoD chain under CJCSM 6510.01B.

Every deadline runs from the incident's discovered time, which the record carries from the moment it opens. The new reporting tool lists the reports an incident owes and when each is due. The incident lead runs it at declaration and whenever the severity or scope changes.

Two outside parties delivered what their rows needed. The component privacy office confirmed its breach reporting procedure, and the privacy officer is told within 1 hour of discovery. The performer confirmed its DC3 reporting for its laptops, within 72 hours through DIBNet, with KESTREL told within one hour.

The DFARS 252.204-7012 terms were checked against the clause's published text on acquisition.gov. They are the 72 hours, the DIBNet portal, the medium assurance certificate, malware submission to DC3, and 90 days of preserved images. The privacy office's own onward timelines could not be confirmed from a public source, so the register does not restate them.

Items to confirm on a live system:
- The component privacy office's onward reporting timelines, confirmed with the office at the IRP's annual review.

## Artifacts

| Artifact | Kind |
|---|---|
| [The reporting register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/reporting.yaml) | Real, in this repository |
| [The reporting tool](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/reporting.py), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/check_reporting.py) and [test](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/test_check_reporting.py) | Real, in this repository |
| [IRP Section 3](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#3-reporting-notification-and-external-communications) | Real, in this repository |
| [The component privacy office's breach reporting procedure](delivery-component-privacy-office.md) | Notional |
| [The performer's DC3 reporting for its laptops](delivery-performer-dc3.md) | Notional |

## How It Was Verified

- The reporting check confirms the register matches IRP Section 3 row for row, the DC3 obligation rests on the flowed-down clause with its 72 hours, and every delivery cited exists.
- Its test confirms the AO, partner, privacy, and DC3 deadlines for records discovered in 2099, and rejects a deadline differing from the IRP, an unknown trigger, and a performer that tells KESTREL late.
