# CO-3.2.2 Cyber Readiness Inspection CRI-2030-014: Evidence Furnished

> **Notional system.** KESTREL is fictional. This record shows what the ISSM furnished for each evidence request, when, and after which releasability review.

| Field | Value |
|---|---|
| Inspection | CRI-2030-014, [the notice](../CO-3.2.1/delivery-notification-cri-2030-014.md) of 2030-02-11 |
| Assembled by | Marcus Oyelaran, ISSM, from the evidence repository |
| Releasability review | The ISSM with program counsel. No recipient is foreign, so the foreign disclosure officer did not join |
| Tranche 1 | E-01 to E-06, due 2030-03-15. Reviewed 2030-03-13 and sent 2030-03-14 |
| Tranche 2 | E-07 to E-12, due 2030-04-01. Reviewed 2030-03-28 and sent 2030-03-29 |
| Sent to | Lt Col Adaeze Brennan, team lead, and Mr. Callum Ostrowski, technical lead (Notional), through the team's file exchange (Notional) |
| On site | 2030-04-15 to 2030-04-19, with Priya Raman, ISSO, daily, and Tomás Herrera, ISSO, as alternate |

## Tranche 1

| Request | Furnished | Notes |
|---|---|---|
| E-01, the authorization decision and conditions | In part | tools/authorization/iatt.yaml, evidence/GV/GV-5/GV-5.7/GV-5.7.4/README.md, and the request for the extension. The tranche left out the AO's decision of 2030-01-08 on that request, evidence/GV/GV-5/GV-5.7/GV-5.7.4/decision-iatt-2028-ext.md. The list had been drafted before the decision was filed and was not rechecked. Priya Raman furnished the decision on site on 2030-04-16 |
| E-02, the IATT and board conditions | In full | tools/authorization/iatt.yaml and tools/authorization/board-conditions.yaml |
| E-03, the SSP, system description, and inventory | In full | docs/06-ssp/index.md, docs/01-system-description.md, and infra/inventory/hosting-baselines.yaml with each asset's STIG or SRG |
| E-04, the POA&M and its history | In full | tools/poam/poam.yaml and docs/07-poam/kestrel-poam.oscal.json |
| E-05, the CSSP annex, review, and directive record | In full | tools/cssp/agreement.yaml, evidence/RS/RS-1/RS-1.7/RS-1.7.1/2029.md, and evidence/RS/RS-1/RS-1.7/RS-1.7.1/delivery-cssp.md |
| E-06, the CMP, VPMP, IRP, and Continuous Monitoring Plan | In full | The current page of each plan in the wiki, exported on 2030-03-13 |

## Tranche 2

| Request | Furnished | Notes |
|---|---|---|
| E-07, a current STIG checklist per asset | In part | evidence/DI/DI-3/DI-3.1/DI-3.1.2/dc-dns-01-rhel9-stig.cklb, a single checklist. The tranche said plainly that no current checklist from STIG Manager exists for any other built asset |
| E-08, credentialed ACAS results per asset | A statement | The tranche said that no credentialed ACAS result exists for any asset, since the scanning in the repository is Notional. evidence/DI/DI-5/DI-5.4/DI-5.4.1/README.md describes the design |
| E-09, the IAVM and tasking order register | In full | infra/vpmp/directives.yaml as it stood, with its three directives |
| E-10, STIG and patch compliance reports | In part | infra/vpmp/compliance.py and infra/vpmp/test_compliance.py, the report code and its test outputs. No live report exists |
| E-11, evidence completeness and quality reviews | In full | evidence/CO/CO-1/CO-1.3/CO-1.3.3/2029-Q3.md and evidence/CO/CO-1/CO-1.3/CO-1.3.3/2029-Q4.md |
| E-12, the CSSP feed health record for 90 days | A statement | evidence/RS/RS-1/RS-1.7/RS-1.7.1/2029.md, with a statement that no 90-day feed health record exists |

## What the Inspection Made of It

The results of 2030-05-24 list the same gaps under E-01, E-07, E-08, E-09, E-10, and E-12. E-01's late item lowered finding F01 from CAT I to CAT II once the team read it. The program's answers to the findings are in [the response](../CO-3.2.3/response-cri-2030-014.md).
