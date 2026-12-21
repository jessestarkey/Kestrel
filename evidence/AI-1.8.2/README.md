# AI-1.8.2: OT-Adjacent AI Risk Assessment Gate

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-12-13, on the demo clock |
| Story | [AI-1.8](https://github.com/jessestarkey/Kestrel/issues/719) |
| Issue | [#721](https://github.com/jessestarkey/Kestrel/issues/721) |
| Performed by | ML Team, with Fleet Operations and Mission Team 2 |
| Approved by | Configuration Control Board, [CCB-2027-156](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None directly, since it composes the threat models and robustness requirements |

## What Was Done

A use case is OT-adjacent when its output can affect a flight and it either runs aboard the fleet or an operator approves its drafts. The check derives that set from the use case inventory and the UAS operators' entitlement, which today gives onboard detection and the mission-planning agent. Each has an assessment before fielding, and the next is due by 2029-12-01.

Each assessment composes three inputs. The first is the use case's threat model gate record, and the second its robustness requirements. The third is a safety-impact determination from the airworthiness and systems-safety authority, received as a Notional delivery. The authority rated onboard detection a Medium risk and the agent a Serious one. Each finding cites the threat model risk or the determination behind it.

The agent's assessment raised one High finding. An operator approving under workload could accept a draft that breaks an airspace constraint the agent misread. It went to the board and the ISSO, and the board decides whether a second operator's approval is needed. Each assessment names the model's registry state as the inventory shows it, and will name the registered version once Certification to Field registers one. AISP Section 5 states the trigger, composition, and escalation path.

Items to confirm on a live system:
- That each assessment is linked from the model's registry entry once Model Registration and Inventory Logging creates it.

## Artifacts

| Artifact | Kind |
|---|---|
| [The OT governance register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/ot-governance.yaml), assessments section, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_ot.py) | Real, in this repository |
| [AISP, Section 5](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#5-ot-and-safety-critical-ai-risk-assessment-and-architecture) | Real, in this repository |
| [The safety-impact determinations](delivery-safety-determination.md) | Notional |

## How It Was Verified

- The check confirms every OT-adjacent use case has an assessment, each naming an existing threat model record, robustness requirements, and a delivered safety determination.
- It confirms every finding cites a risk in its threat model, every High finding is escalated to the board and the ISSO, and each assessment is due again within 400 days.
- Its test rejects an unassessed use case, a finding citing no known risk, and an unescalated High finding.
