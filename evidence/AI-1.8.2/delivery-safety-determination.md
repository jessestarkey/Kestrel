# Delivery: Safety-impact determinations for the OT-adjacent AI use cases

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from the program's airworthiness and systems-safety authority would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | The program's airworthiness and systems-safety authority |
| Delivered | Safety-impact determinations SSA-2028-01 for onboard detection and SSA-2028-02 for the mission-planning agent, under the authority's MIL-STD-882E system safety process (notional) |
| Delivery date | DATE-PENDING |
| Received by | ML Team, with Fleet Operations |
| Unblocks | AI-1.8.2 |

## What Was Delivered

The authority assessed each use case's worst credible mishap with the boundary as designed, where no model commands the aircraft. It assigned each a severity category and a probability level, and from them a risk level, as its system safety process requires.

- **SSA-2028-01, onboard detection.** A wrong cue could lead an operator to a wrong payload decision. The authority rated it Marginal and Remote, a Medium risk, because the operator confirms every track before acting.
- **SSA-2028-02, the mission-planning agent.** A draft that breaks an airspace constraint could be approved and flown. The authority rated it Critical and Remote, a Serious risk, because an operator's approval is the only barrier between the draft and the flight.

Both determinations assume the boundary holds: no AI path reaches an actuator, and every agent draft passes the operator approval queue.

## What It Allows KESTREL to Build

- The safety input to each OT-adjacent AI risk assessment in `tools/ai/ot-governance.yaml` (AI-1.8.2).
- The High finding on the agent's drafts, which the assessment escalated to the board and the ISSO.

## Limits and Open Terms

- A determination is current for a year, or until a trigger in AISP Section 5 fires. The authority reissues it with each assessment.
- The authority asks the board to decide whether a second operator's approval is needed for plans that cross a controlled airspace boundary. That decision is open with the High finding.
