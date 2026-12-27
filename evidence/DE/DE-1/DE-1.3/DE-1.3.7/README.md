# DE-1.3.7: AI and Agent Detection Rule Authoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-09-24, on the demo clock |
| Story | [DE-1.3](https://github.com/jessestarkey/Kestrel/issues/1094) |
| Issue | [#1620](https://github.com/jessestarkey/Kestrel/issues/1620) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-2027-189](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

The Security Team wrote eight detection rules for the AI estate in `ai-agent-threats.yaml`. They read records KESTREL already collects, so no source was added. The agent action records come from the shared logging library's agent class, and the serving findings and logged prompt checks come from the AI gateway's traces. The gateway traces each request's checks and verdicts but never its text.

Three rules are content patterns, which match known attack text. They raise instruction text inside a tool call's parameters, encoded or bulk data leaving through them, and prompts that hide text from the people who read them. The patterns follow the Agent Threat Rules categories for instruction injection and tool-parameter exfiltration. Five rules are behavioral, since a rephrased attack passes a pattern. They raise a tool call outside an agent's established pattern, a delegation chain that does not start with the session's person, and a secret read followed by egress in one session. They also raise a response withheld for repeating its system prompt, and a caller crafting prompts against the guards.

Each rule names its MITRE ATLAS techniques in the correlation register, as do four rules built earlier for the AI estate. The coverage statement now lists 15 covered, 44 partially covered, and 11 uncovered techniques. Gaps GAP-02, GAP-04, GAP-05, and GAP-06 are closed. The techniques no rule raises yet moved to GAP-09, GAP-10, and GAP-11, each due 2030-06-30. CMP Section 11 sets the procedure.

## Artifacts

| Artifact | Kind |
|---|---|
| [The AI and agent rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/ai-agent-threats.yaml) | Real, in this repository |
| [The correlation register](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/correlation.yaml)'s custom entries and `ai_rules` block | Real, in this repository |
| [The coverage statement](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/coverage.yaml), with the closed and new gaps and a pending review | Real, in this repository |
| [The correlation check](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/check_correlation.py), rule (4), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/test_check_correlation.py) | Real, in this repository |
| [CMP Section 11](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#11-traffic-inspection-tuning) | Real, in this repository |
| The rules' backtest over 30 days of live agent and gateway records | Notional |

## How It Was Verified

- `render.py --check` confirms the rendered saved searches match the YAML, and `check.py` holds every rule to a severity, a queue, a schedule, suppression fields, and a drilldown.
- `check_correlation.py` fails an AI rule with no ATLAS technique or kind, a rule set with only one kind, and an agent behavior the design names with no rule. Its test rejects five such broken copies.
- `check_coverage.py` confirms every named detection exists, the latest review's counts match the statement, and no closed gap holds an uncovered technique.
