# RK-1.8.2 Summary 2030-06 Correction: Correction to the June 2030 Monthly Summary

> **Notional system.** KESTREL is fictional. This record shows how a correction to a monthly continuous monitoring summary is filed beside the summary as sent.

| Field | Value |
|---|---|
| Month | 2030-06, the summary filed 2030-06-28 |
| Corrects | [The June summary](summary-2030-06.md), kept as sent |
| Filed | 2030-06-30, on the demo clock |
| Filed by | Marcus Oyelaran, ISSM |
| Sent to | The government AO |
| eMASS record | KESTREL monthly continuous monitoring summary, 2030-06, correction (Notional) |
| Condition | C5 of the decision on IATT-2028-EXT2 |

## Why This Correction Is Filed

The government AO decided the full Continuous Monitoring Plan on 2030-06-26, under condition C12. The decision and the AO's comments of the same date reached the ISSM through eMASS on 2030-06-30, two days after the June summary was filed. The summary therefore reports C12 as open and states that the AO made no decision in June.

Each summary reads the records as they stood on the month's last day, and on 2030-06-30 those records hold the decision. Condition C5 keeps the summary as sent, so this record sets out what changed.

## What the Summary Got Wrong

| Section | As sent | What the records show | Record |
|---|---|---|---|
| Conditions | C12, due 2030-06-14, Open, with no next step | C12 closed on 2030-06-26 with the AO's decision. The AO found both steps met on time and recorded no breach | `evidence/GV/GV-5/GV-5.7/GV-5.7.3/decision-c12-conmon-plan.md` |
| Conditions | No rows for K1 to K3 | The decision set K1, publish version 2.0 by 2030-07-10, K2, record each decision by 2030-07-10, and K3, send each metric's standing with the addendum by 2030-07-31. K2 closed on 2030-06-30 | `tools/authorization/iatt.yaml`, `evidence/GV/GV-5/GV-5.7/GV-5.7.3/c12-decision-recorded.md` |
| Determination | The government AO made no decision in June that the records show | The AO approved the full plan as version 2.0 on 2030-06-26, effective 2030-07-01, with version 1.0 in force through 2030-06-30 | `evidence/GV/GV-5/GV-5.7/GV-5.7.3/decision-c12-conmon-plan.md` |
| Determination | C12 stays open until the AO decides, and version 1.0 stays the plan in force | Version 1.0 stays in force through 2030-06-30 only. The July summary is the first that version 2.0 governs | `evidence/GV/GV-5/GV-5.7/GV-5.7.3/decision-c12-conmon-plan.md` |

The AO's comments of 2030-06-26 made no decision, and they ask for three answers, which the ISSM tracks in `evidence/GV/GV-5/GV-5.7/GV-5.7.3/ao-comments-2030-06-answers.md`.

## Effect on the Determination

The determination's account of what the ISSM sent in June stands. The summary was right about the records the ISSM held when it was filed, and it was not right about the month's end. Every other figure in the summary stands, including the overdue milestones, the open items by severity, and the test traffic standing.

## Second Correction, Filed 2030-07-31

The ISSM filed this second correction on 2030-07-31, with the July summary, under the same eMASS record. It corrects one sentence of the June summary, which the C14 re-verification showed to be wrong.

| Section | As sent | What the records show | Record |
|---|---|---|---|
| Determination | Kendra Voss and Priya Raman re-verified the closures of POAM-2030-004 and POAM-2030-011 on 2030-06-24, and both closures held | POAM-2030-004's closure held. POAM-2030-011's closure did not, since the SCA's Revision 1 of ASR-2030-01-F13 on 2030-06-30 kept the benchmark part, and the item reopened that day. The C14 report of 2030-07-15 names the same mismatch | `evidence/GV/GV-5/GV-5.7/GV-5.7.3/c14-mismatch-report.md`, POAM-2030-011 in `tools/poam/poam.yaml` |

POAM-2030-011 closed again on 2030-07-30, verified by Tomás Herrera on the dated benchmark extract (`evidence/DI/DI-3/DI-3.2/DI-3.2.4/poam-2030-011-verification-2030-07.md`). Every other statement of the June summary and of the first correction stands.
