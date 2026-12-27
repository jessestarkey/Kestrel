# RC-1.4.3: OT Backup Restoration Coordination with Plant Operations

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [RC-1.4](https://github.com/jessestarkey/Kestrel/issues/1296) |
| Issue | [#1299](https://github.com/jessestarkey/Kestrel/issues/1299) |
| Performed by | Fleet Operations' operations lead, with the Platform Team lead |
| Approved by | [CCB-2027-175](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

Fleet Operations' operations lead and the Platform Team lead agreed in writing how fleet equipment is restored. Every restore runs inside a maintenance window with Fleet Operations present. Outside a window, only the operations lead may authorize an emergency restore, and never to a station with an aircraft airborne under its control.

The agreement names the state each class must reach first. A station hands off any sortie and leaves the rotation, launch and recovery equipment is safed and locked out, an aircraft sits on the ground with its datalinks silent, and a terminal stops radiating. A restore passes the fleet patch register's post-window checks before the window closes, or the prior known-good version is restored instead. An incident's restore passes the clean-state gate first. The agreement is revisited when equipment, a process, or a site changes, after any emergency restore, and each year.

## Artifacts

| Artifact | Kind |
|---|---|
| [The OT capture register, restoration section](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/ot-captures.yaml) | Real, in this repository |
| [Contingency Plan Section 4, Fleet equipment captures](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan#4-backup-policy-retention-and-geographic-protection) | Real, in this repository |
| The signed restoration agreement | Notional |

## How It Was Verified

- [The OT capture check](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/check_ot_captures.py) holds the register to the secure baselines, the zone model's window, the backup jobs, the fleet patch register, the contingency roster, and the Contingency Plan. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/test_ot_captures.py) breaks each rule and runs the archive tool on invented captures dated in 2099.
- The backup strategy check confirms the coverage baseline's revision to version 2.1 was reissued to the policies, the jobs, and the exports.
- The check fails when the operations lead did not agree the rules, when anyone else may authorize an emergency restore, when a class has no safe state, or when no post-window check covers a class.
