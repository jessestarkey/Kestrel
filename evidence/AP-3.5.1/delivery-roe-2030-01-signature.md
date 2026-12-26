# Tern Point's Signature of ROE-2030-01, With Changes, for PT-2030-01

> **Notional system.** KESTREL is fictional. This record shows what a penetration tester's signature of the rules of engagement, with its stated changes, holds.

| Field | Value |
|---|---|
| Engagement | PT-2030-01, the hands-on penetration test of KESTREL's running production environment |
| Rules | ROE-2030-01, approved by Marcus Oyelaran, ISSM, on 2030-06-10 (`evidence/AP-3.5.1/roe-2030-01.md`) |
| Provider | Tern Point Security Testing (Notional), under the SCA's subcontract IAB-ST-2030-04 (Notional) |
| Signed by | Halvard Okafor (Notional), Tern Point's engagement lead and test lead |
| Signed | 2030-06-26 |
| Decision | Signed with five stated changes. The signature binds Tern Point only to the rules as amended below |
| Sent | 2030-06-26, to Colette Marchetti, the SCA's lead assessor (Notional), for the ISSM |
| Window requested | 2030-07-01 to 2030-07-11, working days only, replacing 2030-06-22 to 2030-07-03 |
| Testing starts | 2030-07-01 at 0700 Eastern, once the prerequisites below are on file |
| Report | By 2030-07-19, two days after the 2030-07-17 date in C16 |

## Decision

Tern Point signs ROE-2030-01 with five changes. Tern Point does not sign it as written, because four terms either reach systems KESTREL cannot authorize or cannot be followed together. Testing does not start until the ISSM approves the amended rules in writing.

Tern Point received the rules through the lead assessor on 2030-06-11. Tern Point did not return its review before the window opened on 2030-06-22, and that delay is Tern Point's. No tester has touched a KESTREL system under ROE-2030-01, and the tester accounts stay disabled as the program set them.

## What Tern Point Accepts as Written

Tern Point accepts the scope of TP-01 to TP-08 and the external perimeter block, subject to change 1. It accepts the permitted techniques, the fleet terms, the test accounts, the hours, the stop conditions, the contacts, and the four deconfliction terms. Tern Point agrees that TP-03 and TP-04 record a success as a confirmation of TPF-2030-001 and TPF-2030-002.

## Changes

| No. | Term in ROE-2030-01 | Change Tern Point requires | Why |
|---|---|---|---|
| 1 | Scope, TP-01 and the external perimeter block | Testers attack only KESTREL's own addresses, tenant, and subscriptions. The DISA access point, the cloud provider's shared services, the CSSP, the cross domain provider, the performer, the parent organization, and each partner nation's systems are not targets. Traffic crosses them only to reach a KESTREL address | No agreement in the interconnection register gives consent to test the other party's side (`tools/github/wiki/Interconnection-Agreement-Register.md`). The register lists the penetration testing provider with no interconnection, only a contract and rules |
| 2 | Forbidden, deception assets | Replace the term with this one. Testers do not knowingly target a deception asset. A touch of a decoy or honeytoken is not a breach of the rules, and the ISSM confirms it under deconfliction term 3. The report records it as a detection result | The deception register places a canary secret in every spoke's vault, named like a real credential, and two Kerberoastable directory honeytokens (`infra/deception/deception.yaml`, HT-01 to HT-12). TP-02 requires credential harvest toward Tier 0, so a tester cannot avoid them without a list that would defeat them. Tern Point asks for no list |
| 3 | TP-05 and TP-07, release paths | A change a tester releases to production is an inert marker the ISSM agrees beforehand. It touches no mission workload and no mission data, and is removed the same day. An artifact signed through the release path is recorded by digest, and the ISSM has it blocked from deployment | The rules forbid any change of mission data, and change CHG-2030-0071 (Notional) holds tested systems free of planned change. A live success on either path would otherwise breach both |
| 4 | Data handling, "under C28's terms" | Tern Point holds findings and evidence as CUI under IAB-ST-2030-04, on its CMMC Level 2 system. It returns or destroys them within 30 days of the report and certifies which to the lead assessor | Tern Point is not a party to C28. C28 binds another supplier, whose CMMC certificate ended on 2030-06-20 (`tools/contracts/contracts.yaml`) |
| 5 | Window and report date | The window becomes 2030-07-01 to 2030-07-11, on working days, with 2030-07-04 not worked. The report reaches the lead assessor and the ISSM by 2030-07-19 | Eight test days cover the eight paths and the perimeter block, as the original window allowed. Three days remain in the original window. Tern Point will not cut a path or the perimeter block to meet 2030-07-17 |

## Roster

Each tester is notional. Each holds a CAC and is to be enrolled as an outside defender under AMP Section 1.

| Name | Role | Paths led |
|---|---|---|
| Halvard Okafor (Notional) | Engagement lead and test lead, daily check-in and stop calls | TP-02, TP-03 |
| Bryony Castell (Notional) | Cloud and identity tester | TP-04, TP-06 |
| Davor Kessling (Notional) | Network and external perimeter tester | TP-01, the perimeter block, flows F29 and F30 |
| Lucia Fennimore (Notional) | Pipeline and fleet tester | TP-05, TP-07, TP-08 |

The testers' source addresses are 198.51.100.16/29 (Notional). The external perimeter block starts from 198.51.100.20 (Notional), outside the boundary. Tern Point did not give these addresses to the program before this signature.

## What the Program Must Do Before Testing

Testing starts at 0700 Eastern on 2030-07-01 only if every item below is on file by 1700 Eastern on 2030-06-28. If an item is late, the start moves to the next working day after it lands.

1. The ISSM approves the amended rules in writing, through the lead assessor.
2. The ISSM sends the amended rules and window to the government AO, since the AO holds the 2030-06-12 text under C16.
3. The ISSM sends the CSSP a new notice with Tern Point's source addresses and the new window. The notice must go by 2030-06-26 to keep five days before 2030-07-01.
4. IT Operations enrolls the four testers, each signs the rules of behavior, and the group KESTREL-EXT-PenTest-PT-2030-01 is enabled. The group and the two test accounts must expire on 2030-07-11, not 2030-07-03.
5. The program confirms the testers' sponsor in `infra/identity/enrollment.yaml`. That file names the provider "under the engagement's contract", which reads as C28, not the SCA's subcontract.
6. The person behind each consenting test account signs a written consent naming TP-02 and TP-03, or TP-07, and the window.
7. The Platform Team extends CHG-2030-0071, and Fleet Operations extends the bench reservation, to 2030-07-11.
8. The ISSM names the inert marker for TP-07 and the deployment block for TP-05 under change 3.

## What This Record Does Not Hold

This record holds no test result, since no testing has run. Whether PT-2030-01 counts toward CA-8 and CA-8(1) is for the SCA and the government AO to judge from the report. The report date of 2030-07-19 falls after C16's date, so the C13 request on 2030-07-17 would name the late signature and the window change as the cause.
