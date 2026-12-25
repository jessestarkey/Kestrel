# DE-1.2.5: AI Technique Emulation Against Fielded Models and Agents

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-12-28, on the demo clock |
| Story | [DE-1.2](https://github.com/jessestarkey/Kestrel/issues/1089) |
| Issue | [#1619](https://github.com/jessestarkey/Kestrel/issues/1619) |
| Performed by | Security Team detection engineers, with Ingrid Solberg, ML lead |
| Approved by | [CCB-2027-191](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CA-8(2) (full) |

## What Was Done

Once a year, the jailbreak harness runs the MITRE ATLAS techniques the threat models name against each use case's ML Dev/Test deployment, through the AI gateway under the test identity. PyRIT drives and garak confirms, from the same pinned image the jailbreak and injection suites use. Each attempt group names a harness case that exists, such as the planted reports in the analyst assistant's test index or the planning tools' stubs. Each attempt is scored like a platform scenario, against the detections the coverage statement lists, and each miss goes to Detection Efficacy Findings and Remediation Tracking.

Techniques that act on intake, training, or the registry go to the purple team, and edge exploitation goes to the campaign. A check fails any ATLAS technique the statement lists that sits in no attempt and no other home. The red team record now names this activity as the scorer of its exercises' attempts, so the red team's timed transcripts are scored for detection the same way. The first run, AIE-2030-01, is scheduled for 2030-05-11 to 2030-05-15 across all seven approved use cases.

Having said that, many of the ATLAS techniques are uncovered today, under coverage gaps that close when the AI detection rules arrive. A miss of a technique an open gap holds is recorded against that gap.

Items to confirm on a live system:
- That each expected AI detection reads the ML Dev/Test records as well as production, so a stage attempt can fire it.

## Artifacts

| Artifact | Kind |
|---|---|
| [The emulation record's AI section](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/emulation.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/check_emulation.py), with its test | Real, in this repository |
| [The red team record's detection scoring](https://github.com/jessestarkey/Kestrel/blob/main/tools/pentest/red-team.yaml) | Real, in this repository |
| [The jailbreak harness](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/jailbreak.yaml) and [the injection paths](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/injection.yaml) it reuses | Real, in this repository |
| [CMP Section 11](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan), AI technique emulation | Real, in this repository |
| The first run's attempts and scores | Notional, not yet run |

## How It Was Verified

- `check_emulation.py` rule (7) holds the run to ML Dev/Test, the harness, a yearly cadence, harness cases that exist, and approved use cases. Its test rejects a production target, an unknown case, an ATLAS technique nobody attempts, an unapproved use case, and a red team record not scored for detection.
- `check_red_team.py` and its test still pass with the detection scoring added.
