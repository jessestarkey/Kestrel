# GV-5.7.3 Condition C16: The Rules of Engagement and Window Sent for PT-2030-01

> **Notional system.** KESTREL is fictional. This record shows what a program sends its AO before a hands-on penetration test of production.

| Field | Value |
|---|---|
| Condition | C16 of [the decision on ATO-2029](../GV-5.7.2/decision-ato-pkg-2030-01.md), ruling 4, rules due 2030-06-14 and report due 2030-07-17 |
| POA&M item | POAM-2030-001, milestone 4 |
| Engagement | PT-2030-01, by Tern Point Security Testing (Notional), under the SCA's subcontract |
| Rules | ROE-2030-01, approved by the ISSM on 2030-06-10, in [`roe-2030-01.md`](../../../../AP/AP-3/AP-3.5/AP-3.5.1/roe-2030-01.md) |
| Sent | 2030-06-12, on the demo clock |
| Sent by | Marcus Oyelaran, ISSM |
| Sent to | The government AO, through eMASS (Notional), with a copy to the SCA, Colette Marchetti |
| Status | Rules sent. The report step stays open, due 2030-07-17 |

## What Was Sent

The ISSM sent the AO ROE-2030-01 as approved, with the test window. The rules had gone to Tern Point for signature on 2030-06-11, so the AO received the same text the provider holds. The engagement is recorded in [`pentest.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/pentest.yaml) under PT-2030-01.

| Term | What the rules set |
|---|---|
| Window | Opening 2030-06-22, with testing in working hours, 0700 to 1900 Eastern |
| Target | The running Platform Prod environment and the data center, not their configuration alone |
| Paths | TP-01 to TP-08, the paths PT-ASR-2030-01 judged from configuration, each tried live |
| Added scope | The external perimeter, which PT-2029-02 never tested, including flows F29 and F30 |
| Excluded | Production AI models and agents, and the deception assets |
| Detection | Detections stay on during the test |
| Report | Due 2030-07-17 under C16 |

## How the Rules Answer Ruling 4

Ruling 4 found that PT-ASR-2030-01 does not count toward CA-8, since no tester touched a live system. ROE-2030-01 therefore requires each path to be tried against the running system. Whether the test counts toward CA-8 and CA-8(1) is for the SCA and the AO to judge from the report.

## What Waits

Tern Point's signature of the rules and its roster are Tern Point's to record, and neither is recorded yet. If the report cannot reach the AO by 2030-07-17, the ISSM sends the request under C13 that day, naming the cause and the party responsible.
