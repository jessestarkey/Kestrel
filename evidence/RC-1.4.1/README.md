# RC-1.4.1: Engineering Workstation/PLC Configuration Backup

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [RC-1.4](https://github.com/jessestarkey/Kestrel/issues/1296) |
| Issue | [#1297](https://github.com/jessestarkey/Kestrel/issues/1297) |
| Performed by | Fleet Operations, with the Platform Team |
| Approved by | [CCB-2027-175](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CP-9 (partial) |

## What Was Done

Fleet Operations now captures the configuration, logic, and firmware record of each fleet equipment class with its manufacturer's supported offline method. The ground control stations, launch and recovery equipment, aircraft, and ground data terminals each have a method in the OT capture register. Every capture reads only, runs in the Tuesday maintenance window, and never uses an agent or a poller on equipment carrying live load. The launch and recovery equipment keeps both the station's source project and the controller's compiled program.

A capture is taken whenever a window changes a device, before the window closes. It travels through the brokered maintenance session into the backup server's staging share, and a new Veeam file job copies it on the 4h policy. No capture carries datalink key material. The ground segment's configuration moved from planned to in place in the coverage baseline, which was revised to version 2.1.

The manufacturers confirmed their supported export methods and what each leaves out, recorded as a notional delivery. The bench spares' first captures are taken in their next window, so the archive holds no capture yet.

## Artifacts

| Artifact | Kind |
|---|---|
| [The OT capture register](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/ot-captures.yaml) | Real, in this repository |
| [The backup jobs, dc-ot-captures](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/jobs.yaml) | Real, in this repository |
| [The service exports, ot-captures](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/exports.yaml) | Real, in this repository |
| [The coverage baseline, version 2.1](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/coverage.yaml) | Real, in this repository |
| [Contingency Plan Section 4, Fleet equipment captures](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan#4-backup-policy-retention-and-geographic-protection) | Real, in this repository |
| [The manufacturers' export method delivery](delivery-manufacturer-backup-tools.md) | Notional |

## How It Was Verified

- [The OT capture check](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/check_ot_captures.py) holds the register to the secure baselines, the zone model's window, the backup jobs, the fleet patch register, the contingency roster, and the Contingency Plan. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/test_ot_captures.py) breaks each rule and runs the archive tool on invented captures dated in 2099.
- The backup strategy check confirms the coverage baseline's revision to version 2.1 was reissued to the policies, the jobs, and the exports.
- The check fails when a connected OT class has no read-only method and no reason it is protected elsewhere, or when the rules stop forbidding an agent, polling, work outside the window, or key material.
