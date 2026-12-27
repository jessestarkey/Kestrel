# AP-3.5.1 PT-2030-01: The Prerequisites Tern Point Set Before Testing

> **Notional system.** KESTREL is fictional. This record shows how a program meets the prerequisites a penetration tester sets before its window opens. No result of the engagement is recorded here.

| Field | Value |
|---|---|
| Engagement | PT-2030-01 |
| Set by | [Tern Point's signature of ROE-2030-01](delivery-roe-2030-01-signature.md), 2030-06-26 |
| Deadline | 1700 Eastern on 2030-06-28, and 2030-06-26 for the CSSP notice |
| Met | Every item, the last at 1530 Eastern on 2030-06-28 |
| Testing starts | 0700 Eastern on 2030-07-01, as Tern Point set |
| Recorded by | Marcus Oyelaran, ISSM |
| Sent to | Colette Marchetti, the SCA's lead assessor (Notional), for Tern Point, at 1600 Eastern on 2030-06-28 |

## Summary

Tern Point set eight prerequisites, and a late one would move the start to the next working day after it landed. Every one was on file before the deadline, so testing starts on 2030-07-01 as Tern Point planned. The ISSM sent the lead assessor this record with each item's date on 2030-06-28.

## Each Prerequisite

| No. | Prerequisite | Owner | Due | Met | Record |
|---|---|---|---|---|---|
| 1 | Approve the amended rules in writing, through the lead assessor | Marcus Oyelaran, ISSM | 2030-06-28 | 2030-06-27 | [Amendment 1](roe-2030-01-amendment-1.md) |
| 2 | Send the amended rules and window to the government AO under C16 | Marcus Oyelaran, ISSM | 2030-06-28 | 2030-06-27 | Transmittal through eMASS (Notional), with [the C13 request](c13-request-pt-2030-01.md) |
| 3 | Send the CSSP a new notice with Tern Point's source addresses and the new window | Marcus Oyelaran, ISSM | 2030-06-26 | 2030-06-26 | Notice to the CSSP watch officer (Notional) |
| 4 | Enroll the four testers, have each sign the rules of behavior, enable the group, and set the group and both test accounts to expire on 2030-07-11 | IT Operations | 2030-06-28 | 2030-06-28 | Account Enrollment requests (Notional) under AMP Section 1 |
| 5 | Confirm the testers' sponsor in the enrollment baseline | Security Team | 2030-06-28 | 2030-06-27 | [`enrollment.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/enrollment.yaml) |
| 6 | Obtain a written consent from the person behind each test account, naming the paths and the window | Marcus Oyelaran, ISSM | 2030-06-28 | 2030-06-28 | Two signed consents (Notional) |
| 7 | Extend CHG-2030-0071 (Notional) and the fleet bench reservation to 2030-07-11 | Owen Pritchard, Platform Team lead, and Fleet Operations | 2030-06-28 | 2030-06-27 | The change calendar and the bench booking (Notional) |
| 8 | Name the inert marker for TP-07 and the deployment block for TP-05 | Marcus Oyelaran, ISSM | 2030-06-28 | 2030-06-27 | Amendment 1, under change 3 |

## Notes on Three Items

The CSSP notice went on 2030-06-26, the day the signature arrived, so the CSSP still had five days before 2030-07-01. It carries the source block 198.51.100.16/29 (Notional), the perimeter block's start address 198.51.100.20 (Notional), the new window, and both test accounts.

The sponsor entry in the enrollment baseline named the provider "under the engagement's contract", which reads as C28. It now names the contract or subcontract that the engagement's entry in the pentest register names. For PT-2030-01, that is the SCA's subcontract IAB-ST-2030-04.

The testers' accounts were enrolled and the group enabled on 2030-06-28, but no tester signs in before 0700 Eastern on 2030-07-01. Each account expires at the end of 2030-07-11, the window's last day.

## A Correction to the Earlier Notice

The pentest register said the CSSP notice of 2030-06-16 carried the testers' source addresses. Tern Point states that it gave the program no address before its signature, and the 2030-06-16 notice held the window and the test accounts only. The register now records that correction, and the notice of 2030-06-26 is the first with the addresses.
