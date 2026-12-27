# RK-2.2.3: Threat Landscape Reporting to Leadership/Risk Function

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [RK-2.2](https://github.com/jessestarkey/Kestrel/issues/1547) |
| Issue | [#1550](https://github.com/jessestarkey/Kestrel/issues/1550) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-2027-173](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

A brief generator now drafts each monthly threat brief from the landscape register, and the analyst edits the draft before it goes out. The draft carries the charter's three sections: what changed, which controls or detections it bears on, and what the analyst recommends and who decides. Every technique reported in the month appears with its verdict, its finding where one exists, and its decider.

The brief in the last month of each quarter is also the quarterly threat landscape assessment. It states what changed over the quarter and supplies the threat context for the Risk Assessment Report and the remediation ranking model. Decisions it asks for go to Governance Decision/Action Item Tracking. A change that cannot wait goes to the ISSM at once, and the register records when the ISSM was told. No brief is filed yet, since the first quarterly cycle is scheduled on the board.

## Artifacts

| Artifact | Kind |
|---|---|
| [The brief generator](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/threat_brief.py) | Real, in this repository |
| [The brief rules in the threat landscape register](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/landscape.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/check_landscape.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/test_check_landscape.py) | Real, in this repository |
| [The Risk Management Program Charter's Section 4](https://github.com/jessestarkey/Kestrel/wiki/Risk-Management-Program-Charter#4-threat-landscape-monitoring-and-reporting) | Real, in this repository |
| Each brief, held in Confluence and linked from the risk register | Notional, would exist in a live system |

## How It Was Verified

The test drafts a quarter-end brief and confirms it carries all three sections, every technique of the month, and the quarterly assessment note. A month with nothing new says so. The check rejects a quarterly cadence, a brief missing one of the charter's sections, and a charter with no pointer to the register. It also rejects an urgent technique with no record of the ISSM being told, and a filed brief naming an unknown technique.
