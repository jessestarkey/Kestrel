# AP-3.5.1 PT-2030-01 Closeout: The Fourteen Flows, the Late Certificate, the Fix Review, and PT-2030-02's Inside Paths

> **Notional system.** KESTREL is fictional. This record shows how a program files a tester's closeout, corrects its own interconnection list against it, and carries the tester's retest request into the next engagement.

| Field | Value |
|---|---|
| Delivery | [Tern Point's closeout of 2030-08-22](delivery-pt-2030-01-closeout.md), with [its structured copy](delivery-pt-2030-01-closeout.yaml) |
| Engagement | PT-2030-01, under ROE-2030-01 as amended by Amendment 1 of 2030-06-27 |
| Received | 2030-08-22, through Colette Marchetti, the SCA's lead assessor (Notional) |
| Read and filed | 2030-08-30, by Marcus Oyelaran, ISSM, with Kendra Voss, ISSO |
| Decision read with it | The government AO's decision ATO-2030 of 2030-08-30, Sections 7, 8, and 11.5, with conditions A9 and A17 |
| Register | [`pentest.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/pentest.yaml), PT-2030-01's `closeout`, `terms`, and `corrections_t6`, and PT-2030-02's `retest_paths` |
| Earlier record | [The report and terms T1 to T6](pt-2030-01-conditions.md), which stays as written apart from its dated corrections |

## Summary

Tern Point's closeout answers the three items the report left open. The ISSM's list of ten untested far sides was incomplete, and fourteen networked flows cross the boundary. The return or destroy certificate came four days late, by Tern Point's own error, and the AO accepts it. Every finding stays open until a retest, and most retests need inside paths that PT-2030-02 did not hold. The ISSM filed both Tern Point records on 2030-08-30, ahead of the 2030-09-06 date A17 sets.

## The Interconnection List Under T6

The ISSM's list of 2030-07-19 was built from the authorization record's connections, not from the access point register. It named F11, F31, F14, F15, F38, F40, F44, F28, F29, and F30. Tern Point built its list from `boundary_flows` in `infra/network/access-point.yaml` and found it incomplete.

| Flow | On the ISSM's list | Tern Point's finding |
|---|---|---|
| F7, F12, F13, F17, F37 | No | Networked flows that cross the boundary, far side untested |
| F11, F14, F15, F29, F30, F31, F38, F40, F44 | Yes | Confirmed, far side untested |
| F28 | Yes | Government media to the intake station, exempt and no network interconnection, neither side tested |

The program accepts the correction, so the far side of all fourteen networked flows went untested, and the KESTREL side of F11, F12, and F13 as well. The correction is filed beside the original list in [the terms record](pt-2030-01-conditions.md), which keeps its list as sent to the AO.

The cause is plain: the ISSM read the interim authorization's connections, which excluded F7, F13, and F17 and never named F12 or F37. The access point register is the boundary's record, so any future list starts from it. The AO adds F37 to the connections in ATO-2030, Section 11.4, on the ISSM's filing of its interconnection record by 2030-09-30.

## The Return or Destroy Certificate

Tern Point certified on 2030-08-22 that it destroyed every copy of KESTREL CUI from PT-2030-01, finishing on 2030-08-21, and returned nothing. The certificate was due on 2030-08-18 under change 4 of Amendment 1. Tern Point states that its records custodian scheduled the destruction against the wrong close date, and that no copy left its CMMC Level 2 system in the extra days.

The program files the certificate as delivered and records the lateness as Tern Point's. The ISSM had asked for it on 2030-08-12 and 2030-08-19, and told the AO on 2030-08-18. The AO accepts the certificate as meeting change 4 in ATO-2030, Section 11.5.

Tern Point now holds nothing from PT-2030-01 that PT-2030-02 could reuse. The program therefore furnishes the PT-2030-01 report and findings record again under PT-2030-02's own rules, once Tern Point signs them.

## Tern Point's View of the Fixes

Tern Point judged the program's work from the records alone and retested nothing. Every finding stays open until a retest shows the retried path fails, which the program's register already holds.

| Finding | Program's work | Tern Point's view | What the program does next |
|---|---|---|---|
| F03 | Three techniques added to the coverage statement under GAP-12 on 2030-07-26 | Partly agrees. The statement is accurate, but each technique is still uncovered | GAP-12's rules by 2030-10-31, under condition A10 |
| F05 | The deception register's reason corrected on 2030-07-26 | Partly agrees. No canary cookie is placed, and the order is sound | A canary cookie once a GAP-12 detection exists |
| F06 | The July attack surface review filed 2030-07-30 | Agrees for July. One review shows the practice started | A review each month, checked through November |
| F01, F02, F04 | Not reported as fixed | Agrees the records show them open | POAM-2030-037, POAM-2030-041, and POAM-2030-032 |

Tern Point raises no objection to the register's ratings, which come from its own inputs on the charter's scale. It also agrees with the re-tier of TPF-2030-001 and accepts the program's answer to O-01. The performer's confirmation of its egress range is still not on file.

## PT-2030-02's Inside Retest Paths

PT-2030-02 is registered as an external test of the outside paths. Tern Point found that four PT-2030-01 findings and TPF-2030-002 need inside paths, and that F05 and TPF-2030-001 need them in part. It asked the ISSM to add those paths and test accounts, or to name another engagement.

The government AO settled the route in condition A9 of ATO-2030 on 2030-08-30. The PT-2030-02 rules go to the AO by 2030-11-13 with inside retest paths, a perimeter block outside every trusted range, and the KESTREL side of the cross domain interface. The engagement's report then reaches the AO by 2030-12-31 under the same condition.

The ISSM therefore added eight retest paths to PT-2030-02 on 2030-08-30, one for each finding Tern Point listed, each with its test account. F04 needs a consenting test account in the ML Team, which IT Operations creates for the window. The source block lies outside 198.51.100.0/27 and 192.0.2.0/27, as `tools/pentest/check.py` holds once the engagement is scheduled. The ISSM asked the lead assessor on 2030-08-30 to concur with the paths before the rules go out.

The register keeps PT-2030-02's area as Outside paths, since the check holds an external test to that area. The inside paths are retests the rules add, not a full test of the inside areas.

## What the AO Decided on PT-2030-01

The AO ruled on 2030-08-30 that PT-2030-01 counts toward CA-8(1) and counts in part toward CA-8 for 2030. The credit covers paths TP-01 to TP-08 and flows F29 and F30. The external perimeter block and the KESTREL side of the cross domain interface are not credited. The register records that ruling, and the 2030 test completes only when PT-2030-02 reports.

The AO also ruled T5 and T6 met with a note. The SCA's concurrence with Amendment 1 came on 2030-08-28, eight weeks after its date, as SCA-2030-08 states.

## What Waits on Others

- **The SCA:** concurrence with PT-2030-02's inside retest paths, asked on 2030-08-30, before the rules go out by 2030-11-13.
- **The performer:** confirmation of its egress range, asked on 2030-07-22.
- **Tern Point:** its signature on PT-2030-02's rules, and the retests in December, reported to the AO by 2030-12-31.

## Dated Lines

- 2030-08-22: Tern Point's closeout and certificate arrived through the lead assessor.
- 2030-08-28: The SCA concurred with Amendment 1 under T5.
- 2030-08-30: The AO decided ATO-2030 with conditions A9 and A17.
- 2030-08-30: The ISSM filed the certificate and the fourteen flows, corrected the T6 list beside the original, and added PT-2030-02's retest paths.
- 2030-08-30: The ISSM asked the lead assessor to concur with the inside retest paths.
