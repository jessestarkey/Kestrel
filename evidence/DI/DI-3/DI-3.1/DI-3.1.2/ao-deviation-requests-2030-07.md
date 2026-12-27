# DI-3.1.2 July 2030 Record: The Four RHEL 9 Deviations Sent to the Government AO

> **Notional system.** KESTREL is fictional. This record shows what a record of deviations sent for risk acceptance holds.

| Field | Value |
|---|---|
| Answers | POAM-2030-035 and POAM-2030-036, milestone 1 of each, due 2030-07-31 |
| Sent | 2030-07-28, on the demo clock |
| Sent by | Marcus Oyelaran, ISSM, through Dana Whitfield, program manager |
| Sent to | The government AO |
| Procedure | The Risk Acceptance Process, under the [Risk Management Program Charter](https://github.com/jessestarkey/Kestrel/wiki/Risk-Management-Program-Charter) |

## What Was Sent

The inspection follow-up of 2030-06-30 found four CAT I rules open on every RHEL 9 host under board deviations alone. A board deviation is not the AO's risk acceptance, so the ISSM sent each to the government AO.

| Rule | Deviation | What replaces the rule | POA&M item |
|---|---|---|---|
| RHEL-09-231190 | CCB-2027-018 | Each KVM host's LUKS2 volume encryption under every guest | POAM-2030-035 |
| RHEL-09-215105 | CCB-2027-098 | The FIPS:KESTREL-CNSA crypto policy, which narrows FIPS mode to the CNSA suite | POAM-2030-036 |
| RHEL-09-255065 | CCB-2027-098 | The SSH server's narrowed cipher list, verified on each host by the baseline role | POAM-2030-036 |
| RHEL-09-255075 | CCB-2027-098 | The SSH server's narrowed MAC list, verified on each host by the baseline role | POAM-2030-036 |

Each request carried the ISSM's score under the Risk Acceptance Process and the role verification of 2030-07-21. Each asked the AO either to accept the deviation or to direct the rule applied as written.

## While It Waits

The decision on each deviation is the government AO's alone. Until it arrives, each rule stays open in every RHEL 9 checklist, and each item's second milestone stays due 2030-09-30. If the AO directs a rule applied as written, the Platform Team applies it under a change record and rescans.
