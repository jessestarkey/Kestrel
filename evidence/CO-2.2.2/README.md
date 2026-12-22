# CO-2.2.2: Assessor Assignment and Coordination

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [CO-2.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (ISSM), Marcus Oyelaran |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log), with the government AO's acceptance of each provider's assessment |
| Controls supported | CA-2 (partial), CA-2(1) (full), CA-2(3) (full), CA-7(1) (full) |

## What Was Done

Every tier names its assessor and the reporting line that decides independence. The SCA reports to the government AO, outside the program, and assesses every yearly tier and two of the quarterly tiers. The ISSOs report to the ISSM, so their quarterly self-assessment of configuration and flaw remediation is not independent. The SCA's Year 2 assessment covers the same controls.

KESTREL accepts the assessments of seven providers for its inherited controls, under four acceptance terms the plan states. Each provider is current in the provider register and was checked within the last quarter. The SCA has been assigned the ATO assessment, and its coordination terms are in the delivery record beside this file.

## Artifacts

| Artifact | Kind |
|---|---|
| [The assessment calendar](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/assessments.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/check_assessments.py) and its test | Real, in this repository |
| [The Compliance Program Plan, Section 2](https://github.com/jessestarkey/Kestrel/wiki/Compliance-Program-Plan#2-control-assessment-scheduling-and-assessor-coordination), whose calendar table the check writes | Real, in this repository |
| [The SCA assignment delivery record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/CO-2.2.2/delivery-sca-assignment.md) | Notional, labelled as such |
| [The provider authorization register](https://github.com/jessestarkey/Kestrel/blob/main/tools/inherited/providers.yaml) | Real, in this repository |

## How It Was Verified

- The check fails if a tier's assessor has no recorded reporting line, or if an assessor recorded as independent reports to the ISSM, the program manager, or the PMO ISSE.
- It fails if a self-assessed tier names no independent tier covering its controls.
- It fails if a provider KESTREL inherits from by authorization is not accepted, lacks the AO's acceptance, has lapsed, or was not checked within the last quarter.
- Its test rejects 24 broken copies, among them an independent assessor inside the program and a lapsed provider.
