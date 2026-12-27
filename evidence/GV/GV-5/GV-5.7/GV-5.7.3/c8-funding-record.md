# GV-5.7.3 Condition C8: The Program Manager's Funding Record for POAM-2028-004 and POAM-2028-005

> **Notional system.** KESTREL is fictional. This record shows how a program manager funds two late POA&M items by name and hours when the AO chooses a funded date over a risk acceptance.

| Field | Value |
|---|---|
| Condition | C8 of [the decision on ATO-2029](../GV-5.7.2/decision-ato-pkg-2030-01.md), ruling 3, funding record due 2030-06-14 |
| Items | POAM-2028-004, owned by the Security Team, and POAM-2028-005, owned by the Platform Team |
| Funded to | 2030-07-31 |
| Decided by | Dana Whitfield, program manager |
| Sent | 2030-06-12, on the demo clock, by the ISSM for the program manager |
| Sent to | The government AO, through eMASS (Notional) |
| Status | Sent. The milestones of 2030-06-14 are met, and both items close by 2030-07-31 |

## The Decision

The AO chose a funded date of 2030-07-31 for both items, not a risk acceptance. RAR-2029-01 said POAM-2028-004 needs a resource decision rather than another date, and its nine slips show why. The program manager therefore names each person, the hours each gives, and the work each person stops to give them.

The hours run from 2030-06-17 to 2030-07-31, about six and a half weeks. They are reserved first, so other work yields to them, and the weekly remediation forum reads them as stated capacity.

## POAM-2028-004: Ten Products Without a Reviewed Design Gate

The ten products are TM-002 to TM-004 and TM-012 to TM-018. Each needs a model run on the register's engine, its owning team's interface confirmation, and a gate review by the PMO ISSE.

| Person | Role in the item | Hours | Work that yields |
|---|---|---|---|
| The contract threat modeler under GOV-2028-017 | Rebuilds the ten models against the current code | 240 | None, since the contract is for this work |
| Jordan Ellery, PMO ISSE | Holds the ten gate reviews, three each week from 2030-06-24 | 60 | Board package drafting moves to the ISSM for the period |
| Owen Pritchard, Platform Team lead | Confirms the interfaces of the seven platform products and GitLab | 40 | The Platform Team's backlog items ranked below 10 |
| Lena Marsh, Tier 0 administrator | Confirms the interfaces of Artifactory and Dependency-Track | 24 | Two weekly forum items |
| Ruth Castellanos, chief engineer | Reviews any gate the PMO ISSE does not clear at once | 16 | None |

The total is 380 hours. The gate reviews end by 2030-07-24, which leaves a week for any model sent back.

## POAM-2028-005: Eleven Confluence Findings

The eleven findings stay open from the Confluence threat model. Seven fixes wait in stage, and four need new work. PLAT-1218 needs a log shipper for Confluence's file logs, and PLAT-1220 needs the IRP tabletop with a Confluence scenario.

| Person | Role in the item | Hours | Work that yields |
|---|---|---|---|
| Owen Pritchard, Platform Team lead | Moves the seven staged fixes to production and re-runs the model | 60 | The Platform Team's backlog items ranked below 10 |
| Lena Marsh, Tier 0 administrator | Builds the log shipper for PLAT-1218 and fixes the other three findings | 120 | The 2030-Q3 directory clean-up, which moves to August |
| The Data Team lead | Confirms the attachment flows the re-run reads | 16 | None |
| Marcus Oyelaran, ISSM | Runs the Confluence tabletop for PLAT-1220, planned for 2030-07-16 | 24 | None |
| Jordan Ellery, PMO ISSE | Reviews the re-run's risk tracking | 16 | Counted with the gate reviews above |

The total is 236 hours. A finding still open on 2030-07-31 may go to the Risk Acceptance Process as its own entry. It cannot carry the item past that date, and it stays out of production scope in any ATO until it closes.

## What the Hours Leave for Other Work

The two Platform Team members named here give 244 hours to these items. The Platform Team lead confirmed that milestone 4 of POAM-2028-002, under C2, still fits in July in the rest of their time. The chief engineer and the PMO ISSE confirmed that the addendum under C11 keeps its dates.

## Result

Both milestones due 2030-06-14 are met on 2030-06-12. The ISSM reports any slip in either item to the AO in writing before the milestone's date, as C8 requires.
