# Delivery: The SCA's Annual Revision of the Security Assessment Plan

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | Colette Marchetti, lead of the Independent Assessment Branch (notional), the SCA, on behalf of the government AO |
| Delivered | Revision SAP-2029-01-R1 in eMASS, the annual revision of Security Assessment Plan SAP-2029-01 for the cycles that open in 2030 (notional) |
| Delivery date | 2029-12-21, three days after the plan's re-approval date of 2029-12-18 |
| Received by | ISSM Marcus Oyelaran |
| Unblocks | RK-1.5.3's 2029 cycle |

## What Was Delivered

The SCA delivered SAP-2029-01-R1, the annual revision the plan's twelve-month rule requires. It arrives three days after the re-approval date, and the branch owns that lateness. The ISSM sent the scope package on 2029-10-15, and the branch did not answer it until this delivery.

The revision is made on the annual trigger alone. The SCTM's assessment scope still matches the scope recorded on 2028-12-17, so no retailoring trigger applies. No reauthorization trigger has fired in 2029, by the status reports of 2029-Q3 and 2029-Q4. No procedure-defect trigger can apply, because no assessment report under the plan has been delivered.

## What the Revision Changes

- **The team is named for each 2030 cycle now.** The branch's coordination terms of 2028-12-30 named assessors for post-ATO cycles only after the ATO decision. That term stalled every SCA cycle since 2029-07-01, because the decision waits on the branch's own SAR. The revision withdraws it.
- **The missed quarterly cycles are closed from records.** The 2029-Q3 and 2029-Q4 cycles for the key and privileged access tiers were never assessed. The 2030-Q1 pass examines the records for both quarters, and each determination states that it was reached late and by examination alone.
- **The ATO assessment's AI testing is completed in January 2030.** Testing of the deployed AI configuration in ML Dev/Test runs from 2030-01-07 to 2030-01-25, under the procedures the AO approved. The SAR states which build each AI determination reflects.
- **Agent identities are examined where they run.** The SSP now records AI agent identities for the coding agent service and the mission-planning agent in production. The AI assessor examines their role assignments and token scope in production for IA-4, IA-5, and AC-6, and never tests there.
- **Testing near deception assets is coordinated in advance.** The first Phase 4 batch added deception, detection validation, and emulation. The branch books each test window through the ISSM with the Security Team, so a test is not read as an incident.
- **The branch reports its own slips.** When a planned phase, role, or delivery falls short by ten working days, the lead assessor tells the government AO and the ISSM in writing. The branch did not do this in 2029.

## What Stays the Same

The scope stays the SCTM's, with 368 controls KESTREL implements in whole or in part and 49 inherited controls. Inherited controls are still assessed through each provider's authorization package, under the AO's acceptance terms. The five environments are unchanged, and the fleet is still reached only through a spare aircraft's equipment on the bench, a spare ground control station, and the simulator.

Every catalog control keeps its NIST SP 800-53A Rev 5 procedure, with examination, interview, and testing as the methods. The local procedures stay limited to SR-11(3) and SA-9(5). The four roles stay as approved, and each reports through the SCA to the government AO. No catalog procedure needed to change, since no cycle has yet produced a result that shows a procedure defect.

## What the 2030 Cycles Look At

- **SC-23**, in each quarterly key pass, by testing Confluence's session handling against POAM-2029-002, which records a session cookie not bound to the signing-in device.
- **IA-3 and AC-3**, in the year 1 cycle, by testing the Confluence shared home's NFS share against POAM-2029-001.
- **SA-15 and RA-3**, in the year 2 cycle that opens on 2030-07-01, against POAM-2028-004 and POAM-2028-005, both delayed and both past their original dates.
- **CM-3, SI-2, and the rest of the change tier**, in the same year 2 cycle, which is the first independent pass over the ISSOs' self-assessments since 2029-Q3.
- **AU-6 and SI-4**, where the first Phase 4 batch added AI-assisted detection and triage. The assessors examine the triage output and test that analysts still review what it closes.
- **IA-4, IA-5, and AC-6**, for the AI agent identities in production, as described above.

## The SAR and the RAR

The branch now expects to deliver the Security Assessment Report on 2030-02-15 and the Risk Assessment Report on 2030-03-08. The RAR follows the SAR because it is written from the SAR's findings and reviewed with the risk owners.

Both slipped for a reason the branch owns. The branch moved its AI assessor to another assessment in April 2029, and did not fill the role before testing ended on 2029-05-31. The AI determinations were left incomplete, so the SAR could not close. The branch did not tell the government AO or the ISSM, and that silence turned a staffing gap into a delay of more than eight months.

## Recommendation to the AO

The SCA recommends that the government AO approve SAP-2029-01-R1, with re-approval due twelve months from the AO's approval. The ISSM and the PMO ISSE should review the recorded scope against the SCTM before the AO decides.

The AO may wish to weigh two points:

1. The quarterly tiers' 2030-Q1 cycles open on 2030-01-01. An approval after 2029-12-31 leaves those cycles opening with no approved plan governing them.
2. The SAR will describe AI testing done eight months after the rest of the fieldwork, on a build that has changed since. The AO may prefer that the SAR's other determinations be confirmed against the current build before the ATO decision.

## What It Allows KESTREL to Build

- The revision entry in the plan record, with its trigger, changes, and the AO's approval once given (RK-1.5.3).
- The scope recorded again for SAP-2029-01-R1, after the ISSM and the PMO ISSE review it (RK-1.5.2).
- Assessor assignments for each SCA cycle that opens in 2030 (CO-2.2.2).

## Limits and Open Terms

- The revision states methods, not results. Every determination still arrives in a Security Assessment Report.
- The revision does not approve itself. It governs no cycle until the government AO approves it.
- The plan and the named assessors live in eMASS under KESTREL's system record, and this repository holds only KESTREL's record of them.
