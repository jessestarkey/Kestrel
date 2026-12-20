# DA-1.2.6: Compartment Separation and Flow Enforcement

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DA-1.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Data Team, with the OPSEC officer |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-3(3) (partial), AC-4(1) (partial), AC-21 (partial) |

## What Was Done

The Data Team wrote the [separation register](https://github.com/jessestarkey/Kestrel/blob/main/infra/access/separation.yaml), which names every allowed movement between zones and every combination that needs a person's review.

- **Flows.** F18 moves released collection from each mission team's zone to the training zone, landing under its raw prefix, and only with verified provenance. Report publication moves each team's reports to its own prefix in the shared reports bucket.
- **The flow policy.** A [flow rule](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/abac/data_flow.rego) denies a movement with no named flow, a row the destination may not hold, a subject who cannot read the source, or a mix of Vendor A and Vendor B data.
- **Aggregation.** Three Notional rules send a combination to a person first: both vendors' data, mission plans with collection, and mission plans with released intelligence. The OPSEC officer owns them and confirms each.

Movement between classification levels stays with the cross domain transfer procedures.

## Artifacts

| Artifact | Kind |
|---|---|
| [The separation register](https://github.com/jessestarkey/Kestrel/blob/main/infra/access/separation.yaml) | Real, in this repository |
| [The flow policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/abac/data_flow.rego) | Real, in this repository |
| [Its tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/abac/data_flow_test.rego) | Real, in this repository |
| The OPSEC officer's confirmation of the aggregation rules | Notional, would exist in a live system |

## How It Was Verified

- The flow tests allow F18 with verified provenance and deny each broken movement, including an unknown destination, a vendor mix, and a row outside the destination. A combination under an aggregation rule returns review rather than allow.
- The access check confirms every flow names rows its destination holds and every aggregation rule names rows and an owner.
- The client's flow call returns allow or review only when the service says so, and deny otherwise.
