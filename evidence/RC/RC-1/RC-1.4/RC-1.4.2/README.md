# RC-1.4.2: OT Asset Firmware and Configuration Version Archival

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [RC-1.4](https://github.com/jessestarkey/Kestrel/issues/1296) |
| Issue | [#1298](https://github.com/jessestarkey/Kestrel/issues/1298) |
| Performed by | Fleet Operations, with the Platform Team |
| Approved by | [CCB-2027-175](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-2(3) (partial) |

## What Was Done

Each fleet equipment capture now becomes a numbered version of its asset, filed by an archive tool into an index that travels with the captures into Veeam. Each version records its date, its window, the change record or fleet patch behind it, who took it, and its SHA-256. A version is marked known good only after the window's post-window checks pass with it loaded.

A restore targets the newest known-good version, never the latest capture by default, since the change a capture recorded may be the fault. Stations keep at least six prior versions, launch and recovery equipment and aircraft four, and terminals three. No version is removed while its asset is fielded. The tool refuses a capture outside the window unless the operations lead authorized it, and refuses a change that is neither a change record nor a fleet patch.

## Artifacts

| Artifact | Kind |
|---|---|
| [The OT capture register](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/ot-captures.yaml) | Real, in this repository |
| [The archive tool](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/ot_archive.py) | Real, in this repository |
| [Contingency Plan Section 4, Fleet equipment captures](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan#4-backup-policy-retention-and-geographic-protection) | Real, in this repository |
| The archive index in the staging share | Notional |

## How It Was Verified

- [The OT capture check](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/check_ot_captures.py) holds the register to the secure baselines, the zone model's window, the backup jobs, the fleet patch register, the contingency roster, and the Contingency Plan. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/test_ot_captures.py) breaks each rule and runs the archive tool on invented captures dated in 2099.
- The backup strategy check confirms the coverage baseline's revision to version 2.1 was reissued to the policies, the jobs, and the exports.
- The test proves the tool files versions in order, refuses captures outside the window or without a change, and targets the newest known-good version rather than the latest capture.
