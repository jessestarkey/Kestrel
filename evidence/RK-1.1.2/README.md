# RK-1.1.2: Methodology Application Guidance and Training

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING |
| Story | [RK-1.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Jordan Ellery, PMO ISSE |
| Approved by | The ISSM, for the Risk Management Program Charter's Section 1, in [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PM-9 (partial) |

## What Was Done

The methodology's worked examples are now KESTREL's own scored findings. Three come from the risk acceptance register: the Confluence NFS share at 2 by 3, Low, the DMZ gateway's containment disposition at 2 by 4, Moderate, and PostgreSQL 15 past its end of life at 2 by 3, Low. The fourth is a prompt injection finding against the mission-planning agent that was first scored 3 by 2, Low, and should have been 3 by 5, High. The training dwells on that one.

The PMO ISSE trained the ISSM, the three ISSOs, and every team lead on 2028-06-30. Each attendee scored the examples before the session, and the session worked through four Notional misses. Two attendees missed the agent's impact, one raised likelihood for end of life alone, and one missed the outage a quarantine causes. From that date nobody scores a risk for the register without this training in the last 12 months.

## Artifacts

| Artifact | Kind |
|---|---|
| [`scoring-training.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/scoring-training.yaml) | Real, in this repository |
| [The scoring training check](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/check_scoring_training.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/test_check_scoring_training.py) | Real, in this repository |
| [The Risk Management Program Charter](https://github.com/jessestarkey/Kestrel/wiki/Risk-Management-Program-Charter), Section 1, Worked examples and Training | Real, in this repository |
| The session's attendance and each attendee's scores | Notional |

## How It Was Verified

- The check passes on four examples and one session with 11 attendees.
- It confirms each register example carries the register's own scores, each rating is the charter's band, and the charter's table shows the same scores.
- Its test passes 13 cases, rejecting an example that disagrees with the register, an absent ISSO or team lead, and a scorer with no training.
