# POAM-2030-009 Closure: The Internal Audit Program and Its First Audit

> **Notional system.** KESTREL is fictional. This record shows what the closure record for a POA&M item on the internal audit program holds.

| Field | Value |
|---|---|
| Item | POAM-2030-009 |
| Finding | SAR-2030-008, under PM-14 |
| Owner | Security Team, with Marcus Oyelaran, ISSM |
| Audit office | The parent organization's internal review office, under Margit Szalai, its chief (Notional) |
| Verified by | Tomás Herrera, ISSO, on 2030-06-27, outside the owning team's work |
| Method | Review, the method that found the weakness |

## What the Item Asked

SAR-2030-008 found that the internal audit program was not built and that no audit of a governing plan had run. Its corrective action asked for two things: a first audit schedule agreed with the internal review office, and the first plan audit. POAM-2030-009 holds each as a milestone.

## What the Records Show

The program holds three deliveries from the office, each filed unchanged and held to its digest in the audit register (`tools/compliance/audits.yaml`). Each date below is the office's own.

1. **The charter.** The office issued the internal audit charter on 2030-02-12. It reports to the parent organization's head of internal review, outside the program manager's chain (`evidence/CO/CO-3/CO-3.1/CO-3.1.1/delivery-internal-audit-charter.md`).
2. **The plan and its schedule.** The office sent its audit plan on 2030-02-26, approved by Margit Szalai. It orders eight engagements by risk score from March 2030 to February 2032, and it reaches every registered document within the two years (`evidence/CO/CO-3/CO-3.1/CO-3.1.2/delivery-audit-plan-2030-2031.md`). This meets milestone 1.
3. **The first audit.** IA-2030-01 audited the policy lifecycle across the governing documents, with fieldwork from 2030-03-02 to 2030-04-10. Its report of 2030-04-28 holds one High, three Moderate, and one Low finding (`evidence/CO/CO-3/CO-3.1/CO-3.1.2/delivery-ia-2030-01-report.md`). Its High finding, IA-2030-01-01, concerns the Continuous Monitoring Plan itself, so the audit examined a governing plan. This meets milestone 2.

The program's side is also on file. The management responses went on 2030-05-14, the day before their due date, and the High finding reached the government AO on 2030-05-02. Each of the five findings has its own POA&M item, POAM-2030-018 to POAM-2030-022.

## How It Was Verified

Tomás Herrera read each delivery against the item's two milestones and the SAR's corrective action. `python tools/compliance/check_audits.py` passes, so each delivery is unchanged, the plan covers every registered document, and each finding of IA-2030-01 has its item.

## What Waits on the Office

The item closes on the program's own records. The office's later work is its own, and three parts of it are not yet on file.

- **The IA-2030-02 notice.** The plan sets the notice for IA-2030-02, the audit of exception, waiver, and risk acceptance handling, on 2030-06-15, with fieldwork from 2030-07-01. No notice is on file. The ISSM asked the office for it on 2030-06-17 and has the access and evidence lists ready when it arrives.
- **Follow-up verification.** The office verifies each IA-2030-01 finding once its item closes, under the charter. IA-2030-01-02 and IA-2030-01-03 fell due on 2030-06-15 and IA-2030-01-01 on 2030-06-30. No verification by the office is on file.
- **The audit's judgment.** Whether each IA-2030-01 finding is resolved is the office's call. This record does not judge it.
