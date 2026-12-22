# DE-1.3.4: Threat Intelligence Enrichment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DE-1.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-5 (partial) |

## What Was Done

The triage playbooks now add a threat context field to every finding as it is raised. It carries the matched indicator's STIX ID, source, and expiry, and the actor, campaign, and malware family the CSSP's collection relates to it.

Enrichment adds context and never a verdict. When nothing matches, the playbook records that no context is known, and the finding keeps its severity. No playbook closes, suppresses, or lowers a finding because of a reputation score.

## Artifacts

| Artifact | Kind |
|---|---|
| [The incident automation register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/automation.yaml), threat_context enrichment | Real, in this repository |
| [The correlation register](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/correlation.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/check_correlation.py), with its test | Real, in this repository |
| [CMP Section 11](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#11-traffic-inspection-tuning) | Real, in this repository |

## How It Was Verified

- The check confirms the playbooks add the field and that a missing match never lowers or closes a finding.
- Its test rejects a register that lets enrichment give a verdict.
