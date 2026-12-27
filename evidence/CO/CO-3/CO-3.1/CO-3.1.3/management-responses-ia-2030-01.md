# CO-3.1.3 Internal Audit IA-2030-01: Management Responses

> **Notional system.** KESTREL is fictional. This record is the program's management response to each finding of the first internal audit, answering what the report asks each response to state.

| Field | Value |
|---|---|
| Report | [IA-2030-01, revision 1.1](../CO-3.1.2/delivery-ia-2030-01-report.md), of 2030-04-28 |
| Responses due | 2030-05-15, 15 business days after the report |
| Sent | 2030-05-14, by Dana Whitfield, program manager |
| Prepared by | Marcus Oyelaran, ISSM, Ruth Castellanos, chief engineer, and Jordan Ellery, PMO ISSE |
| Sent to | Owen Takahashi, lead auditor, and Margit Szalai, chief of the internal review office (Notional) |
| Tracking | One Jira record per finding, AUD-101 to AUD-105 (Notional), under CO-3.1.3 |
| POA&M items opened | POAM-2030-018 to POAM-2030-022, on 2030-05-14 |

The program accepts all five findings of the audit and gives each a dated plan. The charter sends a finding to the POA&M only once it passes its due date unverified. The office verifies each fix against records made after it, which takes up to 30 days, so no fix can be verified by its due date. The ISSM therefore opened each item on the day of this response.

## IA-2030-01-01, High: The Continuous Monitoring Plan

| The report asks | The response |
|---|---|
| Which version and proposed changes PKG-2030-01 carried, and what remains | PKG-2030-01 carried the plan page at version 1.4 with the 2030 Section 3 paragraph, as the page digest in evidence/GV/GV-5/GV-5.8/GV-5.8.3/pkg-2030-01.yaml shows. It carried none of the eight proposed changes in tools/conmon/reviews.yaml. Versions 1.1 to 1.4, the paragraph, and the eight changes all remain for the AO |
| How the page shows the version in force | By 2030-06-14 the page states that version 1.0 is the plan in force and versions 1.1 to 1.4 are proposed. The same day the ISSM sends the full plan to the AO, asking for a decision by 2030-07-31 |
| Whether and when the check changes | Yes, by 2030-06-30. The policy check will fail when an AO-reserved document's current version cites no AO decision of that version |

The finding went to the AO on 2030-05-02, as [its record](ia-2030-01-01-to-ao.md) shows. POAM-2030-018 carries the corrective action, with its completion due on 2030-07-31.

## IA-2030-01-02, Moderate: Versions and Changes With No Recorded Approval

| The report asks | The response |
|---|---|
| Where each approval exists | No approval record exists for ASP 1.25.1, KMP 1.12, AMP 2.24, or CP 1.5. Each goes to its approving authority by 2030-06-15. CMP 1.17, AI/ML Governance Charter 0.16, and SCRM 1.3 each have a decision, but it does not name the content it approved, so each page takes a correction row by 2030-06-15 |
| How version rows will cite decisions | The board took the four 2030 page changes at its meeting of 2030-05-12: CP Section 1's backup baseline 2.2, the ASP's waiver review rule, the VPMP's baseline window records, and Section 2 of the POA&M procedure. The board's secretary wrote a version row for each that day, citing the decision. Each later version row cites its decision the same way |
| Who reconciles monthly, and from when | The ISSM reconciles every page's version rows with the decision log each month, from the 2030-06 cycle, until a check does it. The policy check takes that comparison by 2030-08-31 |

POAM-2030-019 carries the action, owned by the chief engineer as board chair, completing 2030-08-31.

## IA-2030-01-03, Moderate: No-Change Reviews

| The report asks | The response |
|---|---|
| Which unrecorded reviews have records made at the time | Three of the six do: the Privacy reviews of 2028-09-27 and 2029-09-25 and the System Security Policy review of 2029-05-08 have cycle records, so each page takes a history row dated to its review. The Rules of Behavior, Media Protection Procedures, and DMP reviews have none |
| How unsupported reviews are redone | Each owner redoes the review by 2030-07-31, files a review record, and adds a history row |
| The date the check changes | By 2030-07-31, the policy check will require a history row for each review_due entry rather than accept the entry alone |

POAM-2030-020 carries the corrective action, with its completion due on 2030-07-31.

## IA-2030-01-04, Moderate: Documents Outside the Register

| The report asks | The response |
|---|---|
| Register extension or procedure list | A procedure list under each standard in tools/policy/framework.yaml, by 2030-06-30, with owner, approver, and review date, read by the policy check |
| A date for each of the five reviews | HSM Security World Ceremony and Break-Glass Account Retrieval by 2030-06-30. Risk Acceptance Process, Key Escrow and Recovery, and Certificate Revocation by 2030-07-31 |
| Who corrects the logging entry and the SCTM AU-1 wording | Jordan Ellery, PMO ISSE, by 2030-06-30. The logging procedures entry will point to CMP Section 15 and its approval |

POAM-2030-021 carries the corrective action, with its completion due on 2030-07-31.

## IA-2030-01-05, Low: Approval Records That Do Not Match

| The report asks | The response |
|---|---|
| A date for each correction | The System Security Policy's two missing triggers by 2030-06-30. The IRP's Approval section by 2030-07-31. The Compliance Program Plan's section approvals by 2030-08-31 |
| Whether the IRP is re-approved as a full plan or its Approval section corrected | Corrected. The Approval section will state the decision behind each version through 1.15, as the decision log records it, rather than the 2028 interim approval alone. A version with no decision goes to the board under IA-2030-01-02 |

POAM-2030-022 carries the corrective action, with its completion due on 2030-08-31.
