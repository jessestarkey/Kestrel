# AP-3.5.1 PT-2030-01: The Findings in Their Tiers, Observation O-01, and the Re-Tier of VULN-3101

> **Notional system.** KESTREL is fictional. This record shows how a program places a penetration test's findings in its remediation tiers and answers the tester's observation and requests.

| Field | Value |
|---|---|
| Report | [Tern Point's report of 2030-07-19](delivery-pt-2030-01-report.md) |
| Triaged | 2030-07-22, by Marcus Oyelaran, ISSM, with Kendra Voss, ISSO |
| Model | The VPMP decision model in [`tiers.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/vpmp/tiers.yaml), applied by [`rank.py`](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/rank.py) |
| Labels | Each target's highest rating in [`criticality.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/criticality.yaml) |
| Register | [`pentest.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/pentest.yaml), findings PT-2030-01-F01 to F06 and TPF-2030-001 |

## Summary

Tern Point raised six findings, and none is Critical or High. The ISSM placed each one in its VPMP tier from the tester's inputs and the target's label. Two fall in the 14-day tier and miss their deadline of 2030-08-02, so each takes a POA&M item. The ISSM also accepted Tern Point's request to re-tier VULN-3101, and answered observation O-01.

## The Findings

| Finding | Target and label | Tier | Deadline | Owner | Route |
|---|---|---|---|---|---|
| F01, user consent against the baseline | Identity provider and directory, mission-critical | 14-day | 2030-08-02 | Platform Team | A new POA&M item and a risk register entry, both requested on 2030-07-22 |
| F02, VDI session hosts with no recorded protection | VDI session hosts, unrated | 60-day | 2030-09-17 | Platform Team | A risk register entry, requested on 2030-07-22 |
| F03, coverage statement missing both known findings' techniques | Security monitoring platform, mission-support | 60-day | 2030-09-17 | Security Team | The coverage statement, done on 2030-07-26 |
| F04, runner-ml with Contributor over a subscription | Source repository and CI/CD pipeline, mission-critical | 14-day | 2030-08-02 | Platform Team | POAM-2030-032, which already tracks the role |
| F05, deception register reason disproved | Security monitoring platform, mission-support | next-upgrade | 2031-01-15 | Security Team | The deception register, done on 2030-07-26 |
| F06, no monthly attack surface review on file | Edge services, mission-essential | 60-day | 2030-09-17 | Security Team | The July and August reviews, filed |

F01 and F02 score 3 by 3, which is Moderate on the charter's Section 1 scale. Each therefore enters the risk register through the penetration-test route. The risk register's owner allocates both entries, and the pentest check fails until they exist.

The criticality register does not rate the VDI session hosts at all. F02 therefore takes no label, and the ranking places it as mission-support. That gap goes to the register's owner with this record, since the hosts carry every person's desktop session.

## Work on Each Finding

Three findings rest on records the Security Team keeps, and the team did the work before their deadlines.

- **F03.** On 2030-07-26 the Security Team added T1539, T1550.004, and T1039 to the coverage statement as uncovered, naming PT-2030-01-F03 as their source. Each sits in the new gap GAP-12, which plans rules over application session records and file share access logs. The July hunt then tested the cookie replay hypothesis against what KESTREL collects.
- **F05.** On 2030-07-26 the Security Team corrected the deception register's reason for placing no session token. Seven applications issue bearer cookies, so a canary cookie would look usable. Placing one needs a deception detection, which the Splunk detection owner writes.
- **F06.** The Security Team held the July review on 2030-07-30 and the August review on 2030-08-27, each as a record in `infra/network/attack-surface-reviews/`. The July review compared the discovery services with the report's perimeter block.

F01, F02, and F04 sit in other owners' areas, so the ISSM sent each to its owner on 2030-07-22. F01 also shares its cause with EMU-2030-01's DEF-0003, which [the program's answer to the C28 provider](../../../../DE/DE-1/DE-1.2/DE-1.2.2/c28-provider-answer-2030-07.md) traces.

None of the six closes until Tern Point retests it and the retried path fails, under AP-3.5.3. The external test PT-2030-02, planned for December 2030, carries those retests.

## The Re-Tier of VULN-3101

Tern Point replayed the Pomerium cookie through the edge from 198.51.100.21, outside the boundary, and Pomerium accepted it. It asked the program to re-tier VULN-3101, the ticket of TPF-2030-001, with exposed set to yes.

On one hand, O-01 shows that address sat inside the performer's trusted egress range. A source outside every trusted range might have been refused. On the other hand, nothing in the repository shows Pomerium checking a client's address after sign-in. Conditional Access governs the Entra ID sign-in, not a cookie the proxy already issued. The access proxy also listens at the edge for any source, under the WAF policy for `access-proxy`.

The ISSM therefore re-tiered TPF-2030-001 on 2030-07-22 with exposed set to yes. With its mission-critical label, the finding moves from the 14-day tier to the 3-day tier. Its deadline, counted from 2030-05-29, has long passed, and POAM-2030-027 already holds the weakness. The re-tier raises the finding's rank in the remediation ranking, and its POA&M owner was asked to weigh the item's severity.

## Observation O-01

Tern Point's block, 198.51.100.16/29, lies inside the performer's egress range, 198.51.100.0/27, in [`adaptive-access.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/adaptive-access.yaml). Conditional Access trusts that range as the performer's managed egress. Neither the signature nor the CSSP notice caught the overlap.

The program answers the observation in two parts. First, the ISSM asked the performer on 2030-07-22 to confirm its true egress range, since the range comes from the performer's own delivery record. Second, the pentest check now fails a scheduled or running engagement whose source block lies inside any party's trusted range. Any retest, starting with PT-2030-02, takes a block outside every party range.

## What Waits on Others

- **The risk register's owner:** the entries for F01 and F02.
- **The POA&M's owner:** a new item for F01, and F04 named in POAM-2030-032's source.
- **The performer:** confirmation of the egress range the adaptive access register trusts.
- **Tern Point:** the retest of each finding, which PT-2030-02 carries in December.

## Dated Line of 2030-08-30

This record is dated 2030-07-22, yet its F06 entry cites the July review of 2030-07-30 and the August review of 2030-08-27. The entry was brought up to date as each review was filed, and the record carried no line saying so. On 2030-07-22, both reviews were still to come and neither record existed. Tern Point's closeout of 2030-08-22 noticed the gap and did not rely on the August review.
