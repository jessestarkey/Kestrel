# Risk Assessment Report: KESTREL ATO Assessment

> **Notional system.** KESTREL is fictional. This record shows what an independent assessor's Risk Assessment Report for an ATO decision holds.

| Field | Value |
|---|---|
| Report | RAR-2029-01, written from SAR-2029-01 |
| Party | The Independent Assessment Branch (notional), the SCA, reporting to the government AO |
| Lead assessor | Colette Marchetti (notional) |
| Inputs | SAR-2029-01 of 2030-02-13, the risk register after its 2029-Q4 review of 2029-12-18, the POA&M, the risk acceptance register, the AO's decision on IATT-2028-EXT of 2030-01-08, and the 2029-Q4 threat landscape brief of 2029-12-20 |
| Method | Section 1 of the Risk Management Program Charter, version 0.18, and the tiers of its Section 2 |
| Delivery date | 2030-03-06, two days before the expected date |
| Delivered to | The government AO, Dana Whitfield as program manager, ISSM Marcus Oyelaran, PMO ISSE Jordan Ellery, and the risk owners the register names |
| Handling | Notional, Unclassified |

## 1. Summary

The aggregate residual risk of operating KESTREL on this record is **High**, and it sits in the flight safety and keys tier, where a High risk is never carried. No single finding or register entry rates High. The High rating comes from AGG-1, where four Moderate and Low findings together leave the live system's controls unproven.

KESTREL is built with care, and its recurring records show the program running its own controls. The risk comes from what has not been shown: that the controls work on the live system, that the AI models are safe to field, and that the pipeline can be recovered. Once conditions R-1 to R-3 are met, the SCA expects the aggregate to fall to Moderate.

**Recommendation.** The SCA recommends that the government AO not grant an ATO until conditions R-1 to R-3 and R-5 below are met. Once they are, the SCA recommends an ATO with conditions R-4 and R-6, with every AI use case excluded from operational use until it is certified.

**The timeline.** The AO's decision of 2030-01-08 extends the IATT to 2030-05-31 and sets the package due 2030-04-15 under C7. The SCA dated each condition it recommends so its evidence can go in that package. R-1 is the one most at risk, since the provider has not answered the ISSM's requests of 2029-07-09 and 2029-10-15. If its report cannot reach the package, the SCA recommends the ISSM send the further extension request by 2030-04-16 under C9, rather than the AO decide an ATO without a penetration test.

## 2. How Risk Was Scored

Each risk is scored on the charter's scales, likelihood and impact each from 1 to 5, and rated by their product. A product of 4 to 6 is Low, 8 to 12 Moderate, and 15 to 16 High. Each risk falls in the appetite tier of the CCSD rows it touches, and the tier decides what the rating requires.

The branch followed the charter's rule to score the worst thing a component can do, not the thing it usually does. Findings that bear on one security objective are also scored together, as the combined risks in Section 5.

## 3. Threat Context

The 2029-Q4 brief added no technique and saw no tracked actor change its targets. Four techniques stand. TTP-2029-001, an instruction planted in content an assistant retrieves, still would succeed against an answer. Datalink jamming, typosquatted packages, and unsafe model files would not succeed against the controls in place.

TA-01, a state-sponsored actor collecting on unmanned ISR programs, targets design data, mission software, and test results. Those assets sit in the source repository and registry that SAR-2030-001 leaves untested and SAR-2030-004 leaves without a backup.

## 4. The Risk of Each Finding

| Finding | Controls | Threat source | Weakness | Mission function | L x I | Rating | Tier | What the tier requires | Why |
|---|---|---|---|---|---|---|---|---|---|
| SAR-2030-001 | CA-8, CA-8(1), CA-2(2) | An adversary with a foothold, or an insider | Exploitable paths to Tier 0, the pipeline signing path, and the ground segment that no tester has tried | Release signing and the command link | 2 x 5 = 10 | Moderate | Flight safety and keys | treat or accept | Impact 5, since the untested scope holds the release signing path and the ground segment. Likelihood 2, since reaching either needs a prior foothold, and the layered controls examined held in every record. |
| SAR-2030-002 | SA-11, RA-9 | An adversary shaping imagery, signals, or reports | Untested model behavior under evasion, poisoning, and injection | Onboard detection, imagery release to partners, and flight planning | 2 x 5 = 10 | Moderate | Flight safety and keys | treat or accept | Impact 5, since AIUC-001 and AIUC-005 can affect a flight. Likelihood 2, because the certification gate refuses an uncertified candidate, and the triage and agent steps are shut today. |
| SAR-2030-003 | CA-5 | An adversary who plants text in a report or a tool response | Open jailbreak and injection findings, among them a multi-turn route that left the approved area | Flight planning and analytic reporting | 2 x 5 = 10 | Moderate | Flight safety and keys | treat or accept | Impact 5 under the charter rule to score the worst a component can do, since a steered plan an operator approves could reach an aircraft. Likelihood 2, since the operator approval gate held in every case and the agents are not in use. |
| SAR-2030-004 | CP-9, CP-10 | Ransomware, corruption, or operator error | No restorable copy of the source repository, the registry, the data lake, or eight other systems | Every rebuild, every release, and mission data retention | 3 x 4 = 12 | Moderate | Mission data | treat or accept | Impact 4, since losing the repository and registry stops release and rebuild. Likelihood 3, since corruption or deletion needs no outside foothold. |
| SAR-2030-005 | CM-4(2) | Configuration error rather than an adversary | Settings never shown to work as designed on the live system | Any mission process on an unconfirmed component | 3 x 3 = 9 | Moderate | Mission data | treat or accept | Matches RISK-2028-011 at 3 by 3. The checks pass on the code, but the live system can differ from it. |
| SAR-2030-006 | SI-2 | A known station software flaw | A fix whose load is unrecorded | Ground control on the spare station and the simulator | 2 x 3 = 6 | Low | Mission data | carried | Low, since only spares and the simulator are in scope and the fix is in a non-urgent tier. |
| SAR-2030-007 | PL-2 | Not a threat source, but a decision made on an inaccurate record | Status that overstates what runs | The authorization decision itself | 2 x 2 = 4 | Low | Analytic availability and development | carried | Low, since the assessor read the records behind each row. |
| SAR-2030-008 | PM-14 | Not a threat source, but practice drifting from the plans | No independent check that the plans are followed | Governance of every process | 2 x 2 = 4 | Low | Analytic availability and development | carried | Low, since the recurring cycle records show the plans being followed on schedule. |
| SAR-2030-009 | CA-2 | Undetected control decay | Controls left unassessed for two quarters and more | Any mission process whose controls decayed unseen | 3 x 3 = 9 | Moderate | Mission data | treat or accept | Likelihood 3, since the gap has already happened once. Impact 3, since the program's own cycle records kept running throughout. |
| SAR-2030-010 | CM-6 | Node drift from the CIS AKS Benchmark | A quarter with no node benchmark | The AKS clusters that run mission workloads | 2 x 3 = 6 | Low | Mission data | carried | Low, since admission and configuration policy still ran and the gap was one quarter. |
| SAR-2030-011 | CM-6(2), SA-5 | An unauthorized change to a setting | No system-wide response owner | Any component outside the AI and endpoint outcomes | 2 x 3 = 6 | Low | Mission data | carried | Low, since drift detection exists for the endpoint and AI estates and the change process gates the rest. |

## 5. Combined Risks

| Combined risk | Built from | L x I | Rating | Tier | What the tier requires |
|---|---|---|---|---|---|
| AGG-1, Control effectiveness in production is unproven | SAR-2030-001, SAR-2030-005, SAR-2030-007, SAR-2030-009 | 3 x 5 = 15 | High | Flight safety and keys | never carried |
| AGG-2, AI use cases are not shown safe to field | SAR-2030-002, SAR-2030-003, RISK-2028-010, O-3 | 2 x 5 = 10 | Moderate | Flight safety and keys | treat or accept |
| AGG-3, The pipeline cannot be recovered if lost | SAR-2030-004 | 3 x 4 = 12 | Moderate | Mission data | treat or accept |

- **AGG-1.** No penetration test has reported, 173 live confirmations are open, the SCTM overstates what runs, and the SCA calendar lapsed for two quarters. Each is Moderate or Low alone. Together they mean nobody has shown that the controls built as code work on the live system, including those around the release signing path and the ground segment. TA-01 targets exactly the design data and mission software this leaves untested.
- **AGG-2.** No model has a robustness result, five T&E findings are open past due, an answer-changing injection raises no detection, and two agents wait on AO acceptances. The gates keep every use case shut today, which is why likelihood stays at 2.
- **AGG-3.** The source repository and the registry have no backup, and the Arizona rebuild depends on both. A loss of either stops every rebuild and release.

## 6. Open POA&M Items and Register Entries

Each open register entry was read against its source. The branch agrees with every current score.

| Register entry | Risk | POA&M | L x I | Rating | Tier | Treatment | Owner | Assessor view |
|---|---|---|---|---|---|---|---|---|
| RISK-2028-003 | Ten products run without a reviewed threat model, so a design flaw in any of them could reach production unexamined | POAM-2028-004 | 3 x 3 = 9 | Moderate | Mission data | mitigate | Jordan Ellery | Agree. Eight slips raise no score, but they show the treatment is not working. |
| RISK-2028-004 | Eighteen accepted Confluence threat model findings passed their due dates with no recorded fix, so the controls they called for may still be missing | POAM-2028-005 | 2 x 3 = 6 | Low | Mission data | mitigate | Owen Pritchard | Agree, as long as the 2030-03-15 re-run marks each finding. |
| RISK-2028-005 | A host that reaches the Confluence shared home's private endpoint can mount the NFS share without authenticating | POAM-2029-001 | 2 x 3 = 6 | Low | Mission data | mitigate | Owen Pritchard | Agree. Reaching the endpoint needs a foothold in the spoke. |
| RISK-2028-006 | Confluence's session cookie is not bound to the device that signed in, so a stolen cookie works from another host until the session ends | POAM-2029-002 | 2 x 3 = 6 | Low | Mission data | mitigate | Owen Pritchard | Agree. A stolen cookie needs an endpoint compromise first. |
| RISK-2028-010 | An injection technique found against one use case on the shared foundation model deployment could succeed against the other three, since each use case's suite tests only its own content path | POAM-2028-006 | 3 x 4 = 12 | Moderate | Flight safety and keys | mitigate | Ingrid Solberg | Agree. TTP-2029-001 still would succeed against an answer. |
| RISK-2028-011 | Live confirmations under four board conditions have missed three dates, so a component could reach test traffic or the authorization package with a setting never shown to work as designed | None | 3 x 3 = 9 | Moderate | Mission data | avoid | Owen Pritchard | Agree, and SAR-2030-005 adds the scale of the gap. |
| RISK-2029-101 | The next foundation model generation can batch tool calls, which the mission-planning agent's approval gate checks only one at a time, so an unapproved call could ride in a batch | None | 3 x 4 = 12 | Moderate | Flight safety and keys | avoid | Ingrid Solberg | Agree. The tool gate change is planned for Phase 5. |
| RISK-2029-102 | A Model Context Protocol server's tool descriptions reach the model as trusted text, so a changed description could steer an agent toward a tool or argument nobody approved | None | 3 x 4 = 12 | Moderate | Flight safety and keys | avoid | Ruth Castellanos | Agree. No agent uses a Model Context Protocol server today. |
| RISK-2029-103 | A Model Context Protocol server holding the agent's token for every tool would let one compromised server reach systems no single tool needs | None | 2 x 4 = 8 | Moderate | Mission data | avoid | Ruth Castellanos | Agree, for the same reason. |

The four open POA&M items map to RISK-2028-003 to RISK-2028-006. POAM-2028-004 has slipped eight times, so its treatment needs a new resource decision, not another date.

## 7. Aggregate Residual Risk

Across 11 finding risks and 9 open register entries, the ratings are 8 Low, 12 Moderate. Two combined risks rate Moderate, and AGG-1 rates High, which sets the aggregate.

AGG-1 at 3 x 5 is the reason the SCA does not recommend authorization now. In the flight safety and keys tier, a High risk is never carried. The tier allows it only to be treated until it falls below High. Conditions R-1 and R-3 are that treatment, and once a penetration test reports and the live confirmations close, AGG-1 falls to Moderate at most.

With R-1 to R-3 and R-5 met, the SCA expects the aggregate residual risk to be Moderate. The Moderate risks left in the flight safety and keys tier, AGG-2, RISK-2028-010, RISK-2029-101, and RISK-2029-102, then need the AO's treatment decision under R-4, since the PMO ISSE's delegated ceiling in that tier is Very Low.

## 8. Recommended Conditions

| No. | Condition | Owner | Due | When |
|---|---|---|---|---|
| R-1 | A full penetration test of production, by the independent provider, reports in time for the package, and every Critical or High finding is closed or accepted by the government AO before the ATO decision. | Marcus Oyelaran, ISSM | Report by 2030-04-15 | In the package |
| R-2 | The source repository, the artifact registry, and the mission data lake have backups in place, each restore-tested against its objective, with POAM-2028-002 reconciled. The other nine systems stay on SAR-2030-004 to 2030-04-30. | Owen Pritchard, Platform Team lead | 2030-04-15 | In the package |
| R-3 | The live confirmations are closed for every component that will carry production traffic, and each one still open has a POA&M item and goes to the AO under IATT condition C4 by 2030-04-07. | Ruth Castellanos, chief engineer | 2030-03-31 | Before the package |
| R-4 | No AI use case enters operational use until it holds a Certification to Field record, and neither agent is deployed until the AO decides ACC-2029-001 and ACC-2029-002. The planning agent waits for its route check as well. | Ingrid Solberg, ML lead | Standing | A term of the ATO |
| R-5 | Every SAR finding has a POA&M item or a risk acceptance, including the five AI T&E findings, so the OSCAL POA&M in the package holds them. | Marcus Oyelaran, ISSM | 2030-03-31 | Before the package |
| R-6 | The monthly continuous monitoring summary, filed as IATT condition C5 now requires, carries into the ATO and shows each finding and each POA&M milestone against its date until it closes. | Marcus Oyelaran, ISSM | Monthly | A term of the ATO |

## 9. Review and Reissue

The branch sent the draft to the ISSM, the PMO ISSE, and each risk owner on 2030-02-24 for the traceability and scoring review RK-1.7.2 sets. Every risk above traces to a SAR finding or a register entry, and every SAR finding appears in a risk. Any correction a reviewer returns is issued as an addendum with both positions.

The branch reissues this report when a reauthorization trigger fires, when the threat brief reports a material change, or when R-1 to R-3 are met, whichever comes first.
