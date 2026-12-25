# DE-1.2.1: Breach and Attack Simulation Platform Deployment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-12-28, on the demo clock |
| Story | [DE-1.2](https://github.com/jessestarkey/Kestrel/issues/1089) |
| Issue | [#1090](https://github.com/jessestarkey/Kestrel/issues/1090) |
| Performed by | Security Team detection engineers, with the supply chain lead and the Platform Team |
| Approved by | [CCB-2027-191](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

AttackIQ Enterprise is the breach and attack simulation platform, under contract C18, which the contracting officer executed after the supply chain lead assessed the supplier. The platform runs on premises in the security monitoring segment. Its one test point, dc-emu-01, is built from the RHEL image like any other server, so it carries the same sensor, forwarder, and audit rules. It sits in the non-production device group, which it is the first host to join.

Three assessments run each month from that test point. They cover the data center hosts, the directory under a standard test account, and the Azure control plane under a Reader account on Platform Dev/Test. Each scenario names one technique from the coverage statement, and destructive techniques run only in simulated mode. Every ATT&CK technique in the statement is either in an assessment or left to the campaign or the purple team, with the reason, and a check fails a technique left nowhere.

The platform reports only whether a scenario ran. A scoring script decides whether it was seen, by matching the run's results to the Splunk notable events and native alerts the coverage statement names for each technique. The first run, BAS-0001, detected 15 of 16 scenarios and missed T1070, and the miss became DEF-0001 under Detection Efficacy Findings and Remediation Tracking.

Items to confirm on a live system:
- The platform's installation form, its sign-in through AD FS, and its offline content import.
- That dc-emu-01 reaches the platform and joins the non-production device group from its tag.
- The two test accounts, created by IT Operations under the AMP.

## Artifacts

| Artifact | Kind |
|---|---|
| [The emulation record](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/emulation.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/check_emulation.py), with its test | Real, in this repository |
| [The scoring script](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/score.py), with its test | Real, in this repository |
| [The test point in the inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/inventories/datacenter/hosts.yml) | Real, in this repository |
| [The supplier register](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/suppliers.yaml) and [the contract register](https://github.com/jessestarkey/Kestrel/blob/main/tools/contracts/contracts.yaml), with AttackIQ assessed and C18 awarded | Real, in this repository |
| [CMP Section 11](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan), Breach and attack simulation | Real, in this repository |
| [The C18 award](delivery-attackiq-award.md) | Notional |
| [Run BAS-0001](BAS-0001.md) and [run BAS-0002](BAS-0002.md), internal runs with invented results | Notional |

## How It Was Verified

- `check_emulation.py` passes, and its test rejects 49 broken copies. Among them are a test point in production or on Tier 0, an assessment run quarterly, a technique left nowhere, and a run whose counts do not add up.
- `test_score.py` confirms a scenario is detected only by an alert the statement names, on its own test point, after it began and within the window, and that a later alert is late.
- `tools/suppliers/check.py` and `tools/contracts/check.py` hold the award to the assessment once the coordinator fills its dates.
