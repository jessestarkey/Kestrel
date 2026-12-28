> **Notional system.** KESTREL is fictional. This page stands in for a Security Impact Analysis record in KESTREL's Jira Service Management, kept with the change record it analyzes. The change it analyzes is real, in the KESTREL repository.

# SIA-2027-0001: Code Ownership of the Application Intake Request Type

> **First record under the intake.** This is the first change analyzed since the Security Impact Analysis intake was built under decision CCB-2027-046. The intake classified it, and the record follows that classification.

## Record Control

| Field | Value |
|---|---|
| SIA Record ID | SIA-2027-0001 |
| Change Record ID | Commit 2836d5b in the KESTREL repository, standing in for the GitLab merge request |
| Originating Change Process | Asset Lifecycle Change Control (`DI-2.2`), a change made as code |
| Requested By | PMO ISSE |
| Analyst | ISSM |
| Date Opened | 2027-11-26 |
| Status | Closed, verified 2027-11-26 |
| Classification / Handling | Notional, Unclassified |

---

## 1. Change Description and Classification

*Traces to GV-5.11.1.*

**What is changing, and why.** The Application Intake request type's definition, in `infra/jira/`, holds the approval step and the routing to downstream security work. It was not on the sensitive path list, so a change to it needed no Security Team review, and the intake classified such a change as standard. This change adds `/infra/jira/` to both code owner sections. It also adds the path to the intake's own classification, as the intake's check requires, and to the GitLab check's coverage samples, with a test case.

**Standard change.** No. The change touches the sensitive path list.

**Intake classification.** The intake job's classification of the changed paths:

| Touches | Yes / No | Which |
|---|---|---|
| Components | Yes | CODEOWNERS, the SIA intake classification, and the GitLab check and its test |
| Authorization boundary | No | None |
| Interconnections | No | None |
| Information types | No | None |
| Control implementations | Yes | CM-3(1) and CM-3(4) through AP-2.18, and SA-3 through AP-1.2 |

**Potentially significant.** The intake flagged no trigger.

**Asset-level analysis received.** None needed. The change alters who must review a file, not what any system does.

---

## 2. Security and Privacy Impact Determination

*Traces to GV-5.11.2.*

| Authorization Element | Impact | Determination and Rationale |
|---|---|---|
| Boundary | None | No network, host, or service changes |
| Interconnections | None | No connection added or changed |
| Information types | None | No type is added, and no data moves |
| Categorization | None | No rating moves |
| Control implementations | Strengthened | CM-3(1) and CM-3(4): one more security-relevant file now needs Platform Team and Security Team approval before merge. SA-3: the intake's approval step and routing can no longer change without that review. |
| Privacy | None | No personal information is touched |

**Affected controls to verify after implementation (carried to Section 5):** CM-3(1), CM-3(4), and SA-3.

**Analyst's conclusion.** The change widens an existing control to a file it should already have covered. It weakens no control and moves nothing the authorization rests on.

**Gap found by this record.** The intake's first run listed the checks for `/infra/pipeline/` without the intake's own check, although its classification file sits there. The change adds that check to the area's verification list.

---

## 3. Emergency Change

Not applicable. This change went through normal review.

---

## 4. Significance Determination and Routing

*Traces to GV-5.11.3.*

**Significant:** No.

**Criterion met, or why none is met.** None of the agreed reauthorization triggers applies. The change adds no interconnection, partner nation, spoke, payload vendor, or foundation model, and leaves the CCSD's information types and tailoring actions as they are.

| Routing | Date | Decision / Reference |
|---|---|---|
| SCA review | Not required | The change is not significant |
| AO decision | Not required | The change is not significant |
| Reported in Periodic Authorization Status Reporting (`GV-5.10.3`) | The first quarterly report after the interim authorization to test | 2028-03-31, in the 2028-Q1 report |
| Configuration Control Board | 2027-11-26 | Approved under CCB-2027-048 |

**Documentation updates required:**

| Artifact | Required? | Owner | Done |
|---|---|---|---|
| CODEOWNERS and the SIA classification | Yes | Platform Team | 2027-11-26 |
| SSP | No | ISSM | The AP-2.18 narrative describes the list without naming each path |
| SCTM | No | ISSM | No control status changes |
| CCSD | No | PMO ISSE | No information type or rating changes |
| ASP | No | PMO ISSE | Section 1 already places the request type under a check |

---

## 5. Post-Change Control Verification

*Traces to GV-5.11.4.*

**Change implemented on:** 2027-11-26.

| Control ID | Implemented Correctly | Operating as Intended | Meeting Its Security and Privacy Requirements | Method / Evidence | Verified By / Date |
|---|---|---|---|---|---|
| CM-3(1), CM-3(4) | Yes | Yes | Yes | Check the sensitive paths and branch protection: CODEOWNERS covers the intake request type, and its test rejects the path left off | ISSM, 2027-11-26 |
| SA-3 | Yes | Yes | Yes | Check the Security Impact Analysis intake: the classification matches CODEOWNERS and names a verifying check for `/infra/jira/` | ISSM, 2027-11-26 |

The intake also listed the build runner, container scanning, and pipeline integrity guard checks, since the classification file sits under `/infra/pipeline/`. The change touches none of their files, so their results confirm only that nothing else moved.

Both checks passed in the Validate infrastructure workflow's [run 48214892906](https://github.com/jessestarkey/Kestrel/actions/runs/48214892906) on main, for commit 2836d5b, as did the three other checks the intake listed.

**Failures:** None.

---

## Closure

**Closed By:** ISSM, 2027-11-26.

**Retention:** Kept with its change record in Jira Service Management for the life of the system. The DMP sets that period for configuration records, CCSD row 11.
