# The Government AO's Comments of June 2030 on Records Sent Without a Decision

> **Notional system.** KESTREL is fictional. This record shows what an authorizing official's comments on records sent for information hold.

| Field | Value |
|---|---|
| From | The government AO |
| Prepared by | Renata Okafor, the AO's action officer (notional) |
| To | Marcus Oyelaran, ISSM, with Dana Whitfield, program manager |
| Date | 2030-06-26 |
| Records read | ROE-2030-01 under C16, the C8 funding record, and the 2030-Q2 authorization status report |
| Decision made | None. Each comment asks for an answer, and the AO weighs each answer when it arrives |

## 1. PT-2030-01 and Condition C16

The rules in `evidence/AP/AP-3/AP-3.5/AP-3.5.1/roe-2030-01.md` meet ruling 4 of the decision on ATO-2029. They test TP-01 to TP-08 against the running system, and they add the external perimeter with flows F29 and F30.

The AO accepts leaving production AI models and agents out of scope, since no AI use case is in operational use. Any ATO will exclude AI use until a Certification to Field record exists, and a later test will cover that use.

The record does not show that testing has started. The window runs from 2030-06-22 to 2030-07-03, and `tools/pentest/pentest.yaml` still marks PT-2030-01 as planned.

Tern Point's signature and roster are not on file, so the tester accounts stay disabled. Each day without a signed roster shortens a twelve-day window that the 2030-07-17 report depends on.

The ISSM tells the AO in writing by 2030-07-01 whether testing has started, and on what date. If the window must move, the ISSM sends the new window before any testing runs under it. The AO does not move the 2030-07-17 report date, and C13 applies if the report cannot meet it.

## 2. The C8 Funding Record

The record in `evidence/GV/GV-5/GV-5.7/GV-5.7.3/c8-funding-record.md` names people and hours, as ruling 3 asked, with one exception. Its largest entry is 240 of the 380 hours for POAM-2028-004, given to the contract threat modeler under GOV-2028-017.

That entry names no person, and it shows no work yielding, since the contract is said to be for this work. However, `tools/governance/steering.yaml` records GOV-2028-017 as funding the modeler from 2029-01-02 to 2029-04-30 only.

The AO found no later record that extends that funding into 2030. The record may be right, but the AO cannot confirm the largest share of the funding from what is on file.

Dana Whitfield sends the AO by 2030-07-03 the modeler's name and the contract action that funds 240 hours to 2030-07-31. If no such action exists, she sends instead the people who will do the work, with their hours.

The AO does not treat the record as inaccurate at this time. If the funding it states did not exist on 2030-06-12, the AO will weigh the record under the term for a second inaccurate report.

## 3. The 2030-Q2 Authorization Status Report

The report in `evidence/GV/GV-5/GV-5.10/GV-5.10.3/2030-Q2.md` shows C12 as open past its date. The decision of 2030-06-26 records that the program met C12's steps on time, and that the open item was the AO's own decision.

The report's row for C16 says only that it is open. The test window was then open with no signed rules on file, which is the standing the AO most needs.

From the July 2030 monthly summary, each row for a condition whose work is under way states where that work stands. A row should not state the condition's status alone.

## 4. Answers Owed

| ID | Answer | Owner | Due |
|---|---|---|---|
| CM-2030-06-01 | Whether PT-2030-01 testing has started, and on what date, with any changed window sent before testing runs under it | Marcus Oyelaran, ISSM | 2030-07-01 |
| CM-2030-06-02 | The contract threat modeler's name and the contract action funding 240 hours to 2030-07-31, or the people who will do the work instead | Dana Whitfield, program manager | 2030-07-03 |
| CM-2030-06-03 | Each condition row in the monthly summary states where its work stands, from the July 2030 summary | Marcus Oyelaran, ISSM | 2030-07-31 |
