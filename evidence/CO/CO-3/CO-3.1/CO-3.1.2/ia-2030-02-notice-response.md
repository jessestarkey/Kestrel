# CO-3.1.2 IA-2030-02 Notice: Receipt, Point of Contact, and Answers to the Office's Questions

> **Notional system.** KESTREL is fictional. This record shows how a program receives an internal audit engagement notice and prepares for fieldwork.

| Field | Value |
|---|---|
| Notice | [IA-2030-02, issued 2030-06-18](delivery-ia-2030-02-notice.md), filed unchanged with [its data](delivery-ia-2030-02-notice.yaml) |
| Engagement | Exception, waiver, and risk acceptance handling |
| Received | 2030-06-18, by Dana Whitfield, program manager |
| Filed | 2030-06-30, on the demo clock |
| Recorded by | Marcus Oyelaran, ISSM |
| Sent to | Margit Szalai, lead auditor, on 2030-06-30 |
| Register | [`tools/compliance/audits.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/audits.yaml), IA-2030-02 |

## The Notice and Its Dates

The office's plan set the notice for 2030-06-15, and the office sent it on 2030-06-18. The notice states that the delay was the office's own. Since the charter needs 10 business days between notice and fieldwork, the office moved the opening from 2030-07-01 to 2030-07-08.

| Step | Date | Source |
|---|---|---|
| Notice in the plan | 2030-06-15 | The audit plan of 2030-02-26 |
| Notice sent | 2030-06-18 | The notice |
| Point of contact named | 2030-06-30, due 2030-07-01 | This record |
| Evidence and confirmations due | 2030-07-03 | The notice, Section 7 |
| Fieldwork | 2030-07-08 to 2030-08-14 | The notice |
| Walkthroughs | The week of 2030-07-08 | The notice |
| Draft report to the program manager | By 2030-08-21 | The notice |
| Report due | 2030-08-31, unchanged | The notice |

The notice went to the program manager on 2030-06-18 and reached the evidence repository only on 2030-06-30. The POAM-2030-009 closure record of 2030-06-27 was therefore right that no notice was on file, but the program had held it for nine days. From this engagement on, the program manager forwards each office record to the ISSM for filing on the day it arrives.

## The Point of Contact

The notice asks the program manager to name one point of contact by 2030-07-01. Dana Whitfield named Tomás Herrera, ISSO, on 2030-06-30, with the appointment letter APPT-2027-002 in force.

The program manager chose him for two reasons. First, he verified the internal audit program's closure under POAM-2030-009, so he knows the office's charter and plan. Second, he neither scores nor approves exceptions, waivers, or acceptances, since the ISSM scores them and the board, the PMO ISSE, and the AO approve them. The engagement's samples therefore do not pass through his own decisions.

## The Evidence Requested

The office asks for eight records by 2030-07-03, and most already sit in the repository, so the program owes a confirmation that the set is complete rather than a copy. The ISSM assigned each request to its holder on 2030-06-30.

| No. | Record | Holder | In the repository |
|---|---|---|---|
| E1 | Every Policy Exception request in the Service Desk, including refusals | ISSM | No. The Service Desk export is Notional and goes to the office directly |
| E2 | The ISSM's risk score for each exception in S1 | ISSM | In part, through each register's approval and decision |
| E3 | Each 30-day expiry notice sent | ISSM | No. The notices sit in email, and the ISSM gathers them |
| E4 | Steering committee minutes for each renewal and trend report | Chief engineer | Yes, under `evidence/GV/GV-1/GV-1.4/GV-1.4.3/` |
| E5 | The quarterly hardening waiver register reviews | Security Team lead | In part, through the trend reports in `tools/exceptions/register.yaml` |
| E6 | The board papers for the five decisions | Chief engineer | The decision log entries only, with the papers Notional |
| E7 | Each acceptance's record, approval, and closure or expiry | PMO ISSE | Yes, in `tools/risk/acceptances.yaml` and `tools/risk/acceptance-events.yaml` |
| E8 | Every register holding a dated departure from a rule, with the reason any is outside the index | PMO ISSE | In part. The exception index and its `not_exceptions` list name most, and the answer below names one it misses |

Read access to the Service Desk's Policy Exception queue goes to the office for the fieldwork period. The walkthroughs with the ISSM, the PMO ISSE, and Owen Pritchard, Platform Team lead, are held for the week of 2030-07-08.

## The Office's Questions

The notice lists four matters the office will test, and two of them ask what the records hold. The program answers both from the repository, as below. Whether either breaks a criterion is the office's judgment, and this record draws no conclusion on it.

**HW-001's renewal count.** The Policy Exception Register shows HW-001 with 0 renewals, while four board decisions set its terms. The count is wrong, and the records show why it is wrong. The exception index maps each tool register's fields to common names, and the hardening waiver register maps no renewals field. The index therefore reads every hardening waiver as never renewed.

HW-001 has held four terms, and CCB-2027-130 set the first, from 2028-08-24 to 2029-02-28. CCB-2027-178 renewed it after the first lapse, CCB-2027-194 after the second, and CCB-2027-199 early, on 2030-03-05, to 2031-02-28, which makes three renewals. The index sends an exception renewed once to the steering committee before its next renewal. The committee minutes of 2029-09, 2029-12, and 2030-03 show the committee reading trend reports that name HW-001, and no committee decision on a renewal of it.

**The ASD STIG deviations.** The four deviations in `infra/policy/asd-stig/mapping.yaml` carry board decisions and expiries but sit outside the Policy Exception Register. The exception index neither reads the file nor lists it in `not_exceptions`. The exceptions check looks for lists named like exceptions, waivers, exemptions, or deviations. The ASD entries are rules in a map whose status reads deviation, so the check never asked for them.

The program's view is that each is a dated departure from a rule, so the index should hold it. The program will not change the index or the waiver register during fieldwork without telling the office. The ISSM proposes both corrections, the renewal count and the ASD index entry, to the board by 2030-07-31, and sends the office the before and after state so sample S4 reads both.

## What Waits

- **The evidence and confirmations**, by 2030-07-03, from each holder above.
- **The walkthroughs**, in the week of 2030-07-08.
- **The board's decision** on the renewal count and the ASD index entry, by 2030-07-31.
- **The draft report**, by 2030-08-21, and the management responses within 15 business days of the final report.
