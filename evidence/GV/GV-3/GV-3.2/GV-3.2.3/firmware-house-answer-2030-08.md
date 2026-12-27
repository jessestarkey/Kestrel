# GV-3.2.3 The Sensor Firmware House's August 2030 Answer: SPRS, the C3PAO Assessment, and the Status Gap

> **Notional system.** KESTREL is fictional. This record shows how a program records a subtier CUI holder whose CMMC certificate lapses before its renewal, and how it reconciles its own dates with the authorizing official's.

| Field | Value |
|---|---|
| Delivery | [The firmware house's answer of 2030-08-28](delivery-firmware-2030-08.md), with [its structured copy](delivery-firmware-2030-08.yaml) |
| Holder | Payload Vendor B's sensor firmware house, Halvorsen Ridge Embedded Systems (Notional), under the C27 subcontract |
| Received | 2030-08-28, through Payload Vendor B and the C27 contracting officer |
| Read | 2030-08-30, by Marcus Oyelaran, ISSM, with Nadia Okafor, supply chain lead |
| Decision read with it | The government AO's decision ATO-2030 of 2030-08-30, Section 11.5 and condition A18 |
| Register | [`contracts.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/contracts/contracts.yaml), the cui_holders entry for the house |
| Sweep | [The 2030 contract security sweep](2030.md), which carries a correction for its miss |

## Summary

The house delivered part of what the ISSM asked on 2030-07-30. It posted a new SPRS self-assessment on 2030-08-12 and held its C3PAO assessment from 2030-08-25 to 2030-08-27. Its certificate still ended on 2030-08-30 with no new status, so it holds KESTREL CUI with no valid CMMC status from that date. The contract check fails the holder until a status posts, and that failure is correct.

## What the Register Now Holds

| Field | Value | Source |
|---|---|---|
| SPRS assessment | 2030-08-12, a basic self-assessment scored 108 of 110 | The house's answer |
| CMMC certificate | Level 2, ended 2030-08-30, not renewed | The house's answer |
| C3PAO assessment | Held 2030-08-25 to 2030-08-27, with an out-brief naming 3.1.20 and 3.10.6 not met | The house's answer |
| C3PAO result | Not posted. The C3PAO expects to post it by 2030-09-25 | The house's answer |
| Status gap | From 2030-08-30, open, with the copies read-only from that day | The house's answer |
| AO ruling | The house's plan accepted, with read-only confirmed by 2030-09-04 and the result or certificate filed by 2030-09-30 | ATO-2030, Section 11.5 |

The out-brief is the assessor's preliminary view, not a result. The register therefore records it under the C3PAO assessment and does not record a CMMC status from it. The self-assessment also does not replace the C3PAO assessment a Level 2 certificate needs, as the house itself says.

## Reconciling the Return or Destroy Dates

Two dates for the house's return or destruction stood in the register. The ISSM's request of 2030-08-31 asked for the renewal or C3PAO result, or else a certified return or destruction by 2030-09-16. The house's own plan, which the AO accepted on 2030-08-30, sets 2030-09-25 and 2030-09-30.

On one hand, 2030-09-16 is stricter, and the house said it would follow a sooner instruction within ten business days. On the other hand, the C3PAO expects to post by 2030-09-25, and an earlier date would destroy the copies before the result the AO is waiting on. The AO also named 2030-09-30 for the ISSM's filing under A18.

The ISSM therefore withdrew the 2030-09-16 date on 2030-08-31 and told Payload Vendor B the same day. The request stays in the register as sent, with a correction beside it. The governing dates are now these: the house returns or destroys every copy if no Conditional or final status posts by 2030-09-25, and certifies it by 2030-09-30. The ISSM files the C3PAO result or the certificate by 2030-09-30.

## What the Program Did

- **Stop on new CUI.** Payload Vendor B shares no new KESTREL CUI with the house until a status posts. The ISSM recorded the stop on 2030-08-31, and the house set its own stop from 2030-08-30.
- **Read-only state.** The ISSM asked Payload Vendor B on 2030-08-30 for written confirmation that the copies are read-only and that no new CUI has reached the house, due 2030-09-04 under A18.
- **The sweep's miss.** The correction on the 2030 sweep record states what the sweep missed and why.

## What Waits on Others

- **Payload Vendor B:** written confirmation of the read-only state, by 2030-09-04.
- **The house's C3PAO:** the assessment result, expected by 2030-09-25.
- **The house:** the result within two business days of its posting, or the return or destruction certificate by 2030-09-30.

## Dated Lines

- 2030-07-30: The ISSM asked for the new SPRS assessment and certificate, or the C3PAO date.
- 2030-08-12: The house posted its SPRS self-assessment.
- 2030-08-25 to 2030-08-27: The C3PAO assessed the house.
- 2030-08-28: The house's answer reached the ISSM.
- 2030-08-30: The certificate ended, the AO accepted the house's plan, and the ISSM asked for the read-only confirmation.
- 2030-08-31: The ISSM stopped new CUI and withdrew the 2030-09-16 date in favor of the AO's dates.
