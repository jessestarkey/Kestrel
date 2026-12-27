# DE-1.2.3: Purple Team Exercise Coordination

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-12-28, on the demo clock |
| Story | [DE-1.2](https://github.com/jessestarkey/Kestrel/issues/1089) |
| Issue | [#1092](https://github.com/jessestarkey/Kestrel/issues/1092) |
| Performed by | Security Team detection engineers, with the CSSP |
| Approved by | [CCB-2027-191](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CA-8(2) (full) |

## What Was Done

The detection engineers and a CSSP watch officer run techniques together twice a year, with the timeline shared. A technique that does not alert is diagnosed in the session, its rule is fixed through a merge request, and it runs again before the session ends. A rule that cannot be fixed in the session becomes a detection finding.

Each session takes the techniques the platform cannot run. These are the pipeline and cluster techniques, which act where no test point runs, and the ATLAS techniques that act on intake, training, or the registry. A check fails a session that leaves any of them out. The first session, PUR-2030-01, is scheduled for 2030-06-03 to 2030-06-07.

The SADD's design text says quarterly, while its ConMon field says semi-annual. The record follows the ConMon field.

## Artifacts

| Artifact | Kind |
|---|---|
| [The emulation record's purple team section](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/emulation.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/check_emulation.py), with its test | Real, in this repository |
| [CMP Section 11](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan), Purple team sessions | Real, in this repository |
| [The CSSP's agreement to join each session](delivery-cssp-purple-team.md) | Notional |
| The first session's timeline and scores | Notional, not yet held |

## How It Was Verified

- `check_emulation.py` rule (6) holds the sessions to at least every 182 days, the CSSP's agreement on file, and the next session taking every technique left to the purple team. Its test rejects a yearly cadence, a missing agreement, and a session that skips a technique.
