# AI-1.7.2: AI Threat Model Creation at Design-Review Gate

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-11, on the demo clock |
| Story | [AI-1.7](https://github.com/jessestarkey/Kestrel/issues/715) |
| Issue | [#717](https://github.com/jessestarkey/Kestrel/issues/717) |
| Performed by | Ingrid Solberg, ML Team lead, with the mission teams for their use cases |
| Approved by | Jordan Ellery, PMO ISSE, at the design gate |
| Controls supported | SA-11(2) (partial), SA-15(2) (partial) |

## What Was Done

Every AI use case now has its AI threat model judged against the taxonomy at the design gate. Each class in a profile's scope was raised by the gate's engine run, ruled out with a reason, or held open as a coverage gap with an owner and due date.

The gate also records the basis it reviewed: the datasets and base models behind each model, who can reach its inference interface, and whether it acts. When that basis changes, the check sends the model back to the gate.

The review found one real gap. TM-007, the imagery sanitizing use case, does not yet model the person-detection model's training data or its registry, so poisoning and extraction are open. The ML Team owns the gap under PLAT-1327, due 2029-03-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The AI threat model profiles](https://github.com/jessestarkey/Kestrel/blob/main/threat-models/ai-profiles.yaml) | Real, in this repository |
| [The gate snapshots](https://github.com/jessestarkey/Kestrel/blob/main/threat-models/gate) | Real, in this repository |
| [The threat model register](https://github.com/jessestarkey/Kestrel/blob/main/threat-models/register.yaml) | Real, in this repository |
| The design gate review record in Confluence | Notional, would exist in a live system |

## How It Was Verified

- The AI threat model check fails if a class in scope was neither raised, ruled out, nor held as a gap, or if a ruled-out class was in fact raised. It also fails if a profile with a gap has no returned gate, or if the gate's basis no longer matches the catalog and the use case inventory.
- The [gate check](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/check_gate.py) and its test still pass.
