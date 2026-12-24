# RK-1.9.1: Emerging Technology Horizon Scanning

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RK-1.9](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office, the chief engineer with the PMO ISSE |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

The watch list now sits in `emerging.yaml` beside the assessments. Ruth Castellanos, the chief engineer, and Jordan Ellery, the PMO ISSE, refresh it every six months over a three-year horizon. Its sources are the program's engineering roadmap and prototypes first, then standards bodies, vendor roadmaps, and research publications. Each entry names its class, its source, and why it could reach KESTREL. The three technologies already assessed are entries that name their assessments. Five more are watched: agent-to-agent protocols, an offline small language model at the ground station, a hyperspectral payload, a software-defined datalink radio, and confidential computing GPUs. The post-quantum transition is left to Post-Quantum Cryptography Readiness, since it is a mandate. The first refresh is dated DATE-PENDING and the next falls due 2029-12-31. Risk Management Program Charter Section 7 describes the list.

## Artifacts

| Artifact | Kind |
|---|---|
| [The watch list in emerging.yaml](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/emerging.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/check_emerging.py) and its test | Real, in this repository |
| [Risk Management Program Charter Section 7](https://github.com/jessestarkey/Kestrel/wiki/Risk-Management-Program-Charter#7-emerging-technology-risk-assessment) | Real, in this repository |
| The watch list's entries and the refresh meeting | Notional |

## How It Was Verified

- `check_emerging.py` rule (7) holds the list to its semi-annual cadence, a named owner, a horizon, and a next refresh by the end of the following half-year that has not passed. Each entry needs a unique ID, a class and source the list names, and a reason, and every assessment traces to one assessed entry, and only one.
- Its test rejects a yearly cadence, a list with no sources, and a refresh more than a half-year out or already past. It also rejects a duplicate ID, an unlisted source or class, an entry naming no assessment, an assessment no entry traces to, and a dropped entry with no reason.
