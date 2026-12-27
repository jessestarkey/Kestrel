# RK-1.7.2 The Program's Review of RAR-2029-01

> **Notional system.** KESTREL is fictional. This record shows the traceability and scoring review a program holds on a Risk Assessment Report, and its response to the delivered report.

| Field | Value |
|---|---|
| Report | [RAR-2029-01](../RK-1.7.1/delivery-rar.md), delivered 2030-03-06 |
| Draft review | The draft arrived on 2030-02-24, and the reviewers returned it on 2030-03-03 |
| Reviewers | Marcus Oyelaran, ISSM, Jordan Ellery, PMO ISSE, and the risk owners Owen Pritchard, Ingrid Solberg, and Ruth Castellanos |
| Response sent | 2030-03-10, to Colette Marchetti, the SCA, copied to the government AO |
| Changes to any score | None. The program changes no score and does not edit the report |

## What the Review Checked

The review had three questions, as RK-1.7.2 sets them. First, does each stated risk trace to a SAR finding or a register entry? Second, does every SAR finding appear in a stated risk? Third, were the scores applied the way Section 1 of the Risk Management Program Charter applies them?

The answer to all three is yes. Each of the 11 finding risks traces to its SAR finding. AGG-1 and AGG-3 trace to findings alone, and AGG-2 adds RISK-2028-010 and the SAR's observation O-3, which the program accepts as a traced source. Every SAR finding sits in at least one stated risk. Each product falls in the charter's band, and each tier matches the CCSD rows the risk touches. `tools/authorization/intake.py --check` holds all of this by rule.

## Compensating Controls the Report Assumes

The guidance asks the review to turn any assumed compensating control into a register entry. The report rests two likelihoods on gates. The operator approval gate holds a planned route, and the certification gate refuses an uncertified candidate. Both are now named in RISK-2030-012, the register entry for AGG-2, as the means by which KESTREL avoids that risk. The report's other assumptions rest on records the register already holds.

## The Responses

**RAR-R1, Section 6.** The table of open items lists POAM-2028-006 against RISK-2028-010. That item completed on 2029-03-30, when the shared injection corpus ran in all four suites (`tools/poam/poam.yaml`). RISK-2028-010 has no open item, and it stays treating because TTP-2029-001 still has no detection over an answer. The score of 3 x 4 is unaffected.

**RAR-R2, Sections 4 and 5.** The report states SAR-2030-005 on its own, and AGG-3 apart from SAR-2030-004. The register merges a risk it already holds into the existing entry, so SAR-2030-005 joined RISK-2028-011, which the report scores the same, and AGG-3 joined RISK-2030-004 (`tools/risk/register.yaml`). The other nine findings and AGG-1 and AGG-2 each have an entry of their own. The deliveries register maps every stated risk to its entry.

## What the Program Did With the Report

The ISSM entered the report's risks on 2030-03-10, as RISK-2030-001 to RISK-2030-012 and the update to RISK-2028-011. AGG-1 rates High in the flight safety and keys tier, where the risk appetite never carries a High risk. KESTREL avoids it by not entering production operation until R-1 and R-3 bring it below High, and its parts are treated through the findings' own items. The program accepts all six recommended conditions and plans R-3 and R-5 by their date of 2030-03-31. R-2 sits with the backup work under `infra/backup/`. R-1 cannot reach the package, since the full test runs in the SCA's annual review from 2030-04-01, so the package discloses it as a known gap.
