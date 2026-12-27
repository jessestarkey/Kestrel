# CO-3.1.2 Internal Audit IA-2030-02, Recorded

> **Notional system.** KESTREL is fictional. This record shows how a program enters an internal audit's draft and final report in its audit register and gives each finding its tracking record and POA&M item.

| Field | Value |
|---|---|
| Draft | [IA-2030-02 draft](delivery-ia-2030-02-draft.md), filed unchanged with [its data](delivery-ia-2030-02-draft.yaml), received 2030-08-21 |
| Report | [IA-2030-02](delivery-ia-2030-02-report.md), filed unchanged with [its data](delivery-ia-2030-02-report.yaml), received 2030-08-28 |
| Area | Exception, waiver, and risk acceptance handling |
| Recorded | 2030-08-30, on the demo clock |
| Recorded by | Tomás Herrera, ISSO, the engagement's point of contact, with Marcus Oyelaran, ISSM |
| Registers | `tools/compliance/audits.yaml` and `tools/poam/poam.yaml` |

## What the Office Delivered

The office sent its draft on 2030-08-21, its planned date, and its final report on 2030-08-28, three days before the plan's date of 2030-08-31. No finding changed between the two. The report holds four Moderate findings and one Low finding, so no finding goes to the AO as a High one.

The report records three scope limits. The Service Desk Policy Exception requests, E1, and the 30-day expiry notices, E3, were not received. The ISSM's risk scores, E2, came only as each register's decision. The draft asks again for E1 and E3 by 2030-09-12.

## What the Program Recorded

| Finding | Rating | Due | Tracking | POA&M item |
|---|---|---|---|---|
| IA-2030-02-01, HW-001 renewed four times without the steering committee | Moderate | 2030-11-30 | AUD-106 | POAM-2030-045 |
| IA-2030-02-02, dated departures outside the exception index | Moderate | 2030-10-31 | AUD-107 | POAM-2030-046 |
| IA-2030-02-03, tool register exceptions skip the ISSM's score and the ladder | Moderate | 2030-11-30 | AUD-108 | POAM-2030-047 |
| IA-2030-02-04, no Policy Exception request or expiry notice on file | Moderate | 2030-10-31 | AUD-109 | POAM-2030-048 |
| IA-2030-02-05, ACC-2028-006's lapse recorded two months late | Low | 2030-10-31 | AUD-110 | POAM-2030-049 |

The audit register holds both deliveries with their digests, the engagement's draft and final report dates, and the report with its five findings. The management responses went on 2030-08-30, ahead of their due date of 2030-09-12, in [their record](../CO-3.1.3/management-responses-ia-2030-02.md).

## What Waits

The office verifies each fix against records made after it, within 30 days of the program reporting a finding closed. A finding not verified closed by its due date stays on its POA&M item. Evidence items E1 and E3 are due to the office by 2030-09-12, under POAM-2030-048.
