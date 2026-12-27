# GV-5.7.3 Condition C8: Reports on POAM-2028-004 and POAM-2028-005

> **Notional system.** KESTREL is fictional. This record shows the written reports a program sends the AO when a condition watches named POA&M items.

| Field | Value |
|---|---|
| Condition | C8 of [the decision on IATT-2028-EXT](../GV-5.7.4/decision-iatt-2028-ext.md), due 2030-05-31 |
| Watched items | POAM-2028-004, owned by the Security Team, and POAM-2028-005, owned by the Platform Team |
| Prepared by | Marcus Oyelaran, ISSM |
| Sent to | The government AO, through eMASS (Notional) |
| Status | C8 open. Four reports sent. The AO confirmed 2030-06-15 on 2030-05-06, then recorded a breach on 2030-05-31 and chose a funded date of 2030-07-31 for both items |

## The Reports

| Date | Item | What it reports |
|---|---|---|
| 2030-02-12 | POAM-2028-004 | The request for the AO's reading of the completion date |
| 2030-03-13 | POAM-2028-005 | The third milestone moves from 2030-03-15 to 2030-05-15, and the completion from 2030-03-31 to 2030-05-31 |
| 2030-03-26 | POAM-2028-004 | The first milestone moves from 2030-03-29 to 2030-05-15 |
| 2030-05-31 | POAM-2028-004 and POAM-2028-005 | Both items missed their 2030-05-15 milestones, and the ISSM asks the AO to choose between a funded date and a risk acceptance |

### 2030-02-12: POAM-2028-004's Completion

POAM-2028-004 already carried a completion of 2030-06-15 when the AO decided on 2030-01-08. The decision itself cites that date. C8 bars any completion past 2030-05-31 without the AO's written decision. The ISSM therefore asked the AO either to confirm that the item may keep 2030-06-15 or to direct it to 2030-05-31.

The request set out why the date stands. The item's last milestone models GitLab, Artifactory, and Dependency-Track by 2030-05-31, and their gate reviews close the item two weeks later. The check holds the item to the later of the limit and 2030-06-15 until the AO answers.

### 2030-03-13: POAM-2028-005's Re-run

The Platform Team owns the eleven Confluence threat model findings still open. The re-run that marks each one was not held, since the Platform Team's engineers moved to the backups of SAR-2030-004 in February. Seven fixes still wait in stage, and the Confluence tabletop for PLAT-1220 did not run. The Platform Team lead asked for 2030-05-15 for the re-run and 2030-05-31 for completion, both within C8's limit.

The ISSM sent this report two days before the milestone's date. The POA&M records the rebaseline on the same day with its reason.

### 2030-03-26: POAM-2028-004's Gate Reviews

Four of the seven platform threat models ran on the register's engine and cleared their gates by 2030-03-26. TM-016 to TM-018 did not. The Security Team lead asked for 2030-05-15 for the first milestone, three days before its old date. This is the item's ninth slip, and the report says so. RISK-2028-003 records the same date and the resource decision point the RAR names.

### 2030-05-31: Both Items Past Their Milestones

Neither item met its 2030-05-15 milestone, and neither slip was reported before that date, as the annual review's finding F08 records. The POA&M records both slips as corrections dated 2030-05-31, not as rebaselines. Each item now carries a milestone due 2030-06-14 for the AO's choice, and its remaining work is due 2030-07-31.

Both dates fall past C8's limit of 2030-05-31. The ISSM therefore sent the slips to the AO with the response to the annual review, and asked through the package addendum for a funded date or a risk acceptance. The register's threat model entries carry 2030-07-31 until the AO decides.

This report also corrects the report of 2030-03-26. That report said four of the seven platform threat models ran on the register's engine and cleared their gates. No model or gate snapshot for TM-012 to TM-015 reached the register, so all seven are still pending.

## The AO's Rulings

The government AO answered the request of 2030-02-12 on 2030-05-06, in [the decision on IATT-2028-EXT2](../GV-5.7.4/decision-iatt-2028-ext2.md), confirming 2030-06-15 for POAM-2028-004. On 2030-05-31, in [the decision on ATO-2029](../GV-5.7.2/decision-ato-pkg-2030-01.md), it treated the late reports of the 2030-05-15 slips as a breach of C8. It found the false report of 2030-03-26 the more serious part.

The AO did not end the authorization, since both items are Medium in the mission data tier and no test traffic rests on them. It chose a funded date of 2030-07-31 for both, which supersedes the confirmation of 2030-06-15. Dana Whitfield sends the named people and hours by 2030-06-14. A second reporting breach or inaccurate report ends the interim authorization to test on the AO's notice.

## How It Is Checked

The authorization record lists each report under C8's watch. Its check fails any rebaseline of a watched item made on or after 2030-01-08 that has no report, or whose report came after the rebaseline or on or after the old date. It also fails any date past the limit with no AO decision recorded, and any date past the one the latest AO decision allows. It fails a second breach while the authorization stands.

## Reports After the Decision on ATO-2029

The decision of 2030-05-31 re-termed C8 to fund and close both items by 2030-07-31. The ISSM keeps sending each slip in writing before its date, and this section records each report from that decision on.

| Date | Item | What it reports |
|---|---|---|
| 2030-07-03 | POAM-2028-004 | Milestones 3 and 4 and the completion cannot meet 2030-07-31, since no contract funds the 240 modeling hours. The program asks the AO to allow 2030-10-16 and 2030-10-31 |

### 2030-07-03: POAM-2028-004's Modeling Milestones

The program manager found on 2030-07-03 that no contract action funds the 240 hours her record of 2030-06-12 gave the contract threat modeler. Her correction is filed beside that record as [c8-funding-record-correction.md](c8-funding-record-correction.md). Without those hours, none of the ten models can be rebuilt by 2030-07-31.

The ISSM sent this report the same day, 28 days before the milestones' date. It asks the AO in writing to allow 2030-10-16 for the seven platform models and 2030-10-31 for GitLab, Artifactory, and Dependency-Track. Those dates assume the contract modification the program manager requested is awarded by 2030-08-30.

The POA&M records the three moves as rebaselines dated 2030-07-03, each stating that it stands only on the AO's written decision. Until the AO answers, ruling 3 applies as written. The ten products stay out of production scope in any ATO until each clears its gate.

POAM-2028-005 is funded in full by named staff, and it does not slip. Its eleven findings are due 2030-07-31 as the AO chose.
