# AI-1.8.4: OT-Adjacent AI Action Human Authorization Gate

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-12-13, on the demo clock |
| Story | [AI-1.8](https://github.com/jessestarkey/Kestrel/issues/719) |
| Issue | [#723](https://github.com/jessestarkey/Kestrel/issues/723) |
| Performed by | Mission Team 2, with Fleet Operations |
| Approved by | Configuration Control Board, [CCB-2027-156](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-3(2) |

## What Was Done

The operator approval queue asks an OPA policy before it releases any plan toward a station. The policy refuses a release unless every condition holds. A UAS operator other than the plan's drafter must have approved it with a smart card, and the approval must cover that exact plan by its hash. The approval must also be under 15 minutes old, never used before, and the queue's own identity must ask for the release.

The agent's workload identity can draft but never approve or release. Thus the AI system does not hold the credential that authorizes its own action. Every decision, released or refused, returns an audit record with the approver's identity, the approval time, and the reasons for any refusal. The queue writes that record to its log.

The tests try to reach the release without a valid approval. They cover the agent approving itself, a plan changed after approval, a replayed or expired approval, and a release requested by anyone but the queue. Each is refused.

Items to confirm on a live system:
- That the approval queue calls the policy on every release and logs each audit record to Splunk, once Mission Team 2 builds the queue with F34 in Phase 3.

## Artifacts

| Artifact | Kind |
|---|---|
| [The release gate policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/ot-actuation/plan_release.rego), with its data and tests | Real, in this repository |
| [The OT governance register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/ot-governance.yaml), gate section, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_ot.py) | Real, in this repository |
| [AISP, Section 5](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#5-ot-and-safety-critical-ai-risk-assessment-and-architecture), the release gate | Real, in this repository |

## How It Was Verified

- The policy's 15 tests cover a sound release, its audit record, a refused release's audit record, and each way around the gate.
- The check confirms the policy's data matches the register, the approver group is the UAS operators' group, and no agent identity can approve.
