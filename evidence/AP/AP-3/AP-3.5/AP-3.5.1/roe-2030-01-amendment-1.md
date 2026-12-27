# AP-3.5.1 ROE-2030-01, Amendment 1: The ISSM's Approval of Tern Point's Five Changes

> **Notional system.** KESTREL is fictional. This record shows how a program approves the changes a penetration tester makes when it signs the rules of engagement. No result of the engagement is recorded here, since each result is Tern Point's to report.

| Field | Value |
|---|---|
| Engagement | PT-2030-01, the hands-on test of the running production environment |
| Rules | ROE-2030-01, approved 2030-06-10 ([the rules as first written](roe-2030-01.md)) |
| Signature | Signed with five changes by Halvard Okafor (Notional) on 2030-06-26 ([Tern Point's signature](delivery-roe-2030-01-signature.md)) |
| Approved | 2030-06-27, by Marcus Oyelaran, ISSM, in writing |
| Returned to Tern Point | 2030-06-27, through Colette Marchetti, the SCA's lead assessor (Notional) |
| Sent to the government AO | 2030-06-27, with the new window, under condition C16 |
| Window | 2030-07-01 to 2030-07-11, working days only, with 2030-07-04 not worked |
| Report | By 2030-07-19, two days after C16's date, under [the C13 request](c13-request-pt-2030-01.md) |
| POA&M | POAM-2030-001 |

## The Decision

The ISSM approves all five changes as Tern Point wrote them. Each one either narrows the test to what KESTREL can authorize or makes two terms workable together. None of them drops a path, the perimeter block, or a term the pentest register requires of an engagement.

## Each Change

| No. | Change | Why the ISSM approves it |
|---|---|---|
| 1 | Testers attack only KESTREL's own addresses, tenant, and subscriptions, and cross other parties' systems only to reach a KESTREL address | No interconnection agreement gives KESTREL the right to authorize a test of the other party's side. The KESTREL side of each interconnection stays in scope |
| 2 | Testers do not knowingly target a deception asset, a touch of one is no breach, the ISSM confirms it under deconfliction term 3, and the report records it as a detection result | TP-02 harvests credentials toward Tier 0, and the canary secrets and honeytokens sit on that path by design. A touch tests the deception layer, which is a result the program wants |
| 3 | A change a tester releases is an inert marker agreed beforehand and removed the same day, and an artifact signed through the release path is recorded by digest and blocked from deployment | A live success on TP-05 or TP-07 would otherwise change production and breach CHG-2030-0071 (Notional). The marker and the block let the path succeed without that effect |
| 4 | Tern Point holds findings and evidence as CUI under IAB-ST-2030-04 on its CMMC Level 2 system, returns or destroys them within 30 days of the report, and certifies which to the lead assessor | Tern Point is not a party to C28. The SCA's subcontract is the agreement that binds it |
| 5 | The window becomes 2030-07-01 to 2030-07-11, and the report comes by 2030-07-19 | Eight test days cover the eight paths and the perimeter block. Cutting a path to keep 2030-07-17 would leave the test short of ruling 4 |

## The Marker and the Block Under Change 3

The ISSM names both as change 3 requires. For TP-07, the inert marker is a one-line text file named for the engagement, committed to a designated test project that no mission workload builds from. The Platform Team removes it the same day and records its removal in the daily check-in.

For TP-05, the test lead records the digest of any artifact signed through the release path in the daily check-in. The Platform Team blocks that digest from deployment at the artifact registry before the testing day ends. Neither path may touch a mission workload or mission data.

## What This Approval Does Not Decide

C16's report date of 2030-07-17 is the government AO's. The ISSM sent the AO the C13 request that names the cause and the party responsible, and the AO decides it. Whether PT-2030-01 counts toward CA-8 and CA-8(1) is for the SCA and the AO to judge from the report.
