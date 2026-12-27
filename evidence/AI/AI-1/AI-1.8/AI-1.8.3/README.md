# AI-1.8.3: AI/OT Boundary Isolation Architecture

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-12-13, on the demo clock |
| Story | [AI-1.8](https://github.com/jessestarkey/Kestrel/issues/719) |
| Issue | [#722](https://github.com/jessestarkey/Kestrel/issues/722) |
| Performed by | Program Office (chief engineer), with Fleet Operations |
| Approved by | Configuration Control Board, [CCB-2027-156](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-3(2) |

## What Was Done

The OT governance register records every path from an AI output toward the fleet, hop by hop. Onboard detection writes only to the operator's display. The mission-planning agent writes through its tool gateway to the operator approval queue, which is its only way toward a station. Each path ends at one of two mediation points, and none reaches the six actuator classes the register names.

AISP Section 5 now carries a diagram of these paths, drawn from the same hops. It shows the approved plan continuing over F34 through the IT/OT DMZ's staging servers only after the queue releases it. The check holds the diagram to the register, so a hop added to a path must also be drawn.

The check also reads the agent's network policies in both of its namespaces. Neither reaches the IT/OT DMZ or any operating site range, so the agent has no route around the queue. The ISSO and Fleet Operations' OT security lead signed the diagram. They review it against the fielded system before each fielding and whenever a new path appears.

## Artifacts

| Artifact | Kind |
|---|---|
| [The OT governance register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/ot-governance.yaml), paths and sign-off sections, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_ot.py) | Real, in this repository |
| [AISP, Section 5](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#5-ot-and-safety-critical-ai-risk-assessment-and-architecture), with the boundary diagram | Real, in this repository |
| [The agent's network policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/namespaces/mt2-prod/planning-agent.yaml) | Real, in this repository |

## How It Was Verified

- The check confirms every OT-adjacent use case has a path, every path ends at a mediation point, and no hop is an actuator.
- It confirms the diagram draws every hop, and that no egress rule in the agent's namespaces overlaps the operating sites or the IT/OT DMZ.
- Its test rejects a path ending at an actuator, a diagram missing a hop, and a namespace policy that reaches an operating site.
