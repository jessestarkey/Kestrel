# RS-1.7.3: Provider Incident Reporting and Directive Handling

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-06-03, on the demo clock |
| Story | [RS-1.7](https://github.com/jessestarkey/Kestrel/issues/1225) |
| Issue | [#1228](https://github.com/jessestarkey/Kestrel/issues/1228) |
| Performed by | Security Team (ISSM) |
| Approved by | Configuration Control Board, [CCB-2027-109](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-7(2) (partial) |

## What Was Done

Reporting to the CSSP and the return path for its directives now follow the annex's terms. The Security Team notifies the CSSP's operations center of every declared incident at declaration, through Jira Service Management. When the service desk is down, the on-call analyst calls on the secure phone instead. The CSSP reports onward to the DoD reporting chain within the timeline CJCSM 6510.01B sets for each category.

The return path has four steps. First, the ISSM acknowledges each directive to the CSSP within 24 hours. Second, the ISSM logs it in Jira Service Management and enters it in the agreement record with its deadline and owning team. Third, the owner acts by the deadline, and the ISSM closes the directive with evidence. Fourth, a directive KESTREL cannot meet goes to the CSSP and the AO before its deadline passes.

The agreement record's check fails a directive missing its owner or deadline, one owned by no KESTREL team, a closed one without evidence, and one closed late without going to the AO. No directive has been received yet, so the record's list is empty and the test proves the rules on a notional one.

## Artifacts

| Artifact | Kind |
|---|---|
| [The CSSP agreement record](https://github.com/jessestarkey/Kestrel/blob/main/tools/cssp/agreement.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/cssp/check.py) and its test | Real, in this repository |
| [IRP, Sections 3 and 8](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#8-cyber-defense-service-provider-coordination) | Real, in this repository |
| The Jira Service Management directive request type | Notional, would exist in a live system |

## How It Was Verified

- The CSSP check confirms incidents reach the CSSP at declaration with a fallback, and directives are acknowledged within a day, tracked, and taken to the AO when unmet.
- Its test rejects a missing fallback, a three-day acknowledgment, an unmet directive kept from the AO, and four broken directives, and accepts a sound one.
