# DE-1.2.2 The C28 Provider's July 2030 Deliveries: What the Program Found, Decided, and Asked

> **Notional system.** KESTREL is fictional. This record shows how a program answers a late supplier's campaign report, its partial certifications, and the points it raises about the program's own scoring.

| Field | Value |
|---|---|
| Deliveries | [The provider's record of 2030-07-24](delivery-provider-2030-07.md), covering the report of 2030-07-12 and the certifications of 2030-07-15 and 2030-07-24 |
| Provider | Greywater Range Security Testing (Notional), the penetration testing provider under contract C28 |
| Read | 2030-07-25, by Marcus Oyelaran, ISSM, with the supply chain lead and the Security Team's detection engineers |
| Decided and sent | 2030-07-25, through the C28 contracting officer |
| Registers | [`emulation.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/emulation.yaml), [`contracts.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/contracts/contracts.yaml), and [`suppliers.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/suppliers.yaml) finding SCRM-28 |

## Summary

The provider delivered its campaign report two days late and its certifications in part. Its revised execution log agrees with the program's scoring, so the result of EMU-2030-01 stands. The program answers its four points below, each from the repository. Two of them, the password sign-in and the consent screen, trace to one cause the repository shows: the Entra ID policies have never been confirmed on the live tenant.

## The Report

EMU-2030-01-R arrived on 2030-07-12 through the contracting officer, two days after the provider's own date of 2030-07-10. Its revised execution log replaces the log of 2030-06-26 and adds the sub-steps the operator notes record. The detection engineers compared each step's time with KESTREL's telemetry on 2030-07-25 and found no step that changes the scoring.

T1078 stays detected, and T1566.001 and T1550.001 stay missed, as [the scoring](emu-2030-01-scoring.md) recorded. DEF-0002 and DEF-0003 stay open to 2030-09-26, as the scoring set them.

## Point 1: Why a Password Signed In

The provider signed in to the engineer's account with a password alone and saw no certificate prompt. The tenant baseline says no user signs in with a password, and the sign-in policy in the repository agrees.

The repository shows three things about the sign-in policy. First, the Entra root's default Conditional Access policy covers every user except the break-glass group and the vendor and partner populations, which have policies of their own. Second, every one of those policies demands a hardware certificate strength, and none admits a password. Third, the board's condition from CCB-2027-100, to confirm the Entra ID policies and certificate-based authentication on the live tenant, has stayed open since 2027 under POAM-2030-006.

Thus, the code admits no password path, while the live tenant admitted one. The cause is that the live tenant runs a sign-in policy the repository does not hold, whether an exclusion or an unapplied policy. Nothing has ever confirmed the live policy against the code. The August threat hunt, HUNT-014, then found single-factor password sign-ins only on the campaign engineer's account, on 2030-05-07 and 2030-05-08.

The fix belongs to the Platform Team's Tier 0 administrators, and the ISSM sent it to them on 2030-07-25. They compare every live Conditional Access policy, exclusion, and authentication method with the Entra root's plan, then remove whatever the code does not hold. They then confirm on the live tenant that a password sign-in is refused, which closes the CCB-2027-100 condition. Until then, the engineer's account stays disabled, as IT Operations set it on 2030-07-26.

## Point 2: The Consent Screen

The engineer saw a user consent screen, not an admin approval request. The repository assigns no permission grant policy to the default user role, so no user should be able to consent. Tern Point's test repeated the grant in its TP-02 path in July, as PT-2030-01-F01.

This screen traces to the same cause as point 1. The live consent setting differs from the code, and no live confirmation has caught it. The same Tier 0 comparison covers the consent setting, under DEF-0003's fix and F01's POA&M item.

## Point 3: The Platform Result for T1550.001

The provider reads BAS-0001's detected result as no evidence that the rule fires on a completed grant. The program agrees with that reading of the result. BAS-0001's scenario requests consent and does not complete a grant, so it showed only part of the technique.

The coverage statement already rates T1550.001 partial on an asserted basis, so its rating does not change. DEF-0003 closes only on a re-run that completes a grant and fires in time, which the purple team stages in Platform Dev/Test.

## Point 4: The Grant Left in the Tenant

The provider could not remove its application's service principal or the delegated grant in KESTREL's tenant. On 2030-07-26, Owen Pritchard, Tier 0 administrator, removed both from the live tenant through a privileged access workstation. He confirmed by directory query that neither remains, and that no other grant names the provider's application.

He also removed the service principal of Tern Point's PT-2030-01 test application the same day. Tern Point revoked that application's grant on 2030-07-11, but the service principal had stayed in the tenant.

## The Certifications

Certification 1 arrived on 2030-07-15 and covers primary storage only. Encrypted backup copies expire on 2030-08-19, and the provider will certify that expiry by 2030-08-21. The ISSM accepts certification 1 for primary storage and holds the backup part open to 2030-08-21.

Certification 2 arrived on 2030-07-24 for the captured artifacts only. The provider asked on 2030-07-22 to keep the execution log and operator notes until 2030-08-07.

On one hand, the notes hold the only record of step 3, which the program needs for DEF-0002. On the other hand, the provider has missed every C28 date since 2029. The ISSM therefore moved the date in writing to 2030-08-07 on 2030-07-25, on one condition. The provider sends the program a copy of the notes before it destroys its own. That part was late on 2030-07-25, from the start of the day until the letter moved its date.

## CMMC Status and PT-2029-01

The Conditional Level 2 (C3PAO) status of 2030-06-24 still stands, with the C3PAO's verification booked for 2030-09-17. The stop on new CUI stays until a final certificate, the PT-2029-01 answers, and every certification are on file. The provider commits to answer the PT-2029-01 questions by 2030-08-09.

## SCRM-28 at Its Due Date

SCRM-28 fell due on 2030-07-31 with three things still owed. The supply chain lead escalated it to the steering committee that day. At an out-of-cycle meeting on 2030-08-02, under GOV-2030-032, the committee kept the finding open to 2030-12-21, the provider's closeout date, and kept the stop on new CUI. It also placed no new task order under C28 until the owed items are on file.

## Dated Lines

- 2030-07-12: EMU-2030-01-R arrived through the contracting officer, two days late.
- 2030-07-15: Certification 1 arrived, for primary storage only and not the backups.
- 2030-07-24: Certification 2 arrived, for the captured artifacts only and not the log.
- 2030-07-25: The ISSM moved the notes' date to 2030-08-07 and sent the sign-in and consent fix to the Tier 0 administrators.
- 2030-07-26: The provider's and Tern Point's service principals were removed, and the engineer's account stayed disabled.
- 2030-07-31: SCRM-28 reached its due date and was escalated to the steering committee.
- 2030-08-02: The steering committee kept SCRM-28 open under GOV-2030-032.
- 2030-08-08: No certification of the notes or copy of them was on file, so the ISSM asked again.
- 2030-08-12: No PT-2029-01 answer was on file after the 2030-08-09 date, so the ISSM asked again.
- 2030-08-22: No certification of the backup expiry was on file after the 2030-08-21 date, so the ISSM asked again.

## What Waits on the Provider

Four things still wait on the provider after August. These are the notes' copy and certification, the backup expiry certification, the PT-2029-01 answers, and the C3PAO's closeout result by 2030-12-21.
