# RK-1.6.2 The Program's Response to SAR-2029-01 and the AI Testing Results

> **Notional system.** KESTREL is fictional. This record shows the factual accuracy check a program returns on a Security Assessment Report, and its response where the report misreads the program's records.

| Field | Value |
|---|---|
| Reports | [SAR-2029-01](../RK-1.6.1/delivery-sar.md), delivered 2030-02-13, and [the AI testing results](../RK-1.6.1/delivery-ai-testing-results.md), delivered 2030-01-28 |
| Draft check | The SAR draft arrived on 2030-02-07, and the ISSM returned the factual accuracy check on 2030-02-12 |
| Response sent | 2030-02-19, to Colette Marchetti, the SCA, copied to the government AO |
| Prepared by | Marcus Oyelaran, ISSM, with Jordan Ellery, PMO ISSE |
| Changes to any determination | None. The program changes no determination and edits neither report |

## How the Check Was Made

The ISSM read every finding, every observation, and each of the 21 determinations other than satisfied against the records each one cites. The intake register checks the rest by rule. Every repository path the two reports cite exists, the SAR holds one determination for each of the 417 controls the plan scoped, and each determination other than satisfied names a finding or a POA&M item (`tools/authorization/intake.py --check`).

The draft check of 2030-02-12 raised the four points below. The SAR as delivered carries none of them, since its Section 9 issues any correction as an addendum carrying both positions. The ISSM therefore restated each one against the delivered report on 2030-02-19 and asked for that addendum. None of the four changes a determination, and the program accepts every finding as written.

## The Responses

**SAR-R1, SAR-2030-001.** The finding says external test PT-2029-02 was never scheduled. The penetration testing register schedules it for 2029-08-06 to 2029-08-10, with its report due 2029-08-24 (`tools/pentest/pentest.yaml`). The test did not run, so the finding stands. The correction is only that a scheduled test failed to run, which is the provider's failure rather than a missing schedule.

**SAR-R2, SAR-2030-001.** The corrective action asks the ISSM to send a further extension request rather than submit without a penetration test. Condition C7 of the decision on IATT-2028-EXT requires the package by 2030-04-15, and the AO's list of what it must hold names no penetration test (`evidence/GV/GV-5/GV-5.7/GV-5.7.4/decision-iatt-2028-ext.md`). The program will therefore do both. It submits the package by 2030-04-15 with the missing test disclosed in the Package Accuracy Attestation, and it sends the extension request by 2030-04-16 under condition C9. The AO then holds the full record and decides between them.

**SAR-R3, SAR-2030-005.** The finding cites "the AO decision on IATT-2028-EXT of 2030-01-08" without a path, although the report states that every evidence path it gives is a repository path. The decision is filed at `evidence/GV/GV-5/GV-5.7/GV-5.7.4/decision-iatt-2028-ext.md`. This is a citation fix only.

**AIT-R1, the owner of SAR-2030-011.** The AI testing results name Marcus Oyelaran, ISSM, as the finding's owner, and the SAR names Jordan Ellery, PMO ISSE. The SAR is the later and governing record, so POAM-2030-012 follows it and names the Program Office, with the PMO ISSE.

## What Follows

Each of the eleven findings goes to the POA&M or the Risk Acceptance Process, as the POA&M procedure requires, and the ISSM opens the items on 2030-02-20. The five AI Cyber T&E findings that SAR-2030-003 names get one item each. The SAR goes into the package through Authorization Package Compilation, with this response beside it.
