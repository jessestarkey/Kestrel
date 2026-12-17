# DI-1.3.3: Tagging Enforcement

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-1.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-8(4) (full) |

## What Was Done

Tags were already required on resource groups, but nothing checked their values, and the plan rule covered resource groups alone. Three points now enforce the tagging framework.

First, the Conftest plan rules deny any taggable resource missing a required tag, any value the framework does not allow, and an end-of-support tag that is neither a date nor `service-managed`. Second, a new Azure Policy definition, `kestrel-allowed-tag-values`, denies the same values at deployment. It sits in the IL5 secure configuration initiative under the same effect as the required tags definition, which the management root sets to Deny. Third, the inventory reconciler now tickets any discovered asset whose tag value falls outside the framework.

The tagging check now holds the plan rules and both policy definitions to the framework's values, so the three cannot drift apart. CMP Section 1 describes the enforcement.

Items to confirm on a live system:
- That the policy's compliance state shows no existing resource outside the framework once it is assigned.

## Artifacts

| Artifact | Kind |
|---|---|
| [The allowed tag values definition](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/definitions/kestrel-allowed-tag-values.json), in [the IL5 secure configuration initiative](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/initiatives/kestrel-il5-secure-configuration.json) | Real, in this repository |
| [The Conftest tag rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/opa/secure_config.rego) and [their tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/opa/plan_test.rego) | Real, in this repository |
| [The tagging check](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/check_tagging.py) and [the reconciler](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/reconcile.py), with their tests | Real, in this repository |
| [CMP, Section 1](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan) | Real, in this repository |
| The initiative's compliance state in Azure Policy | Notional, would exist in a live system |

## How It Was Verified

- The Conftest tests confirm an untagged network, a misspelled owner, an unknown environment, a wrong payload vendor, and an undated end-of-support are each denied.
- The tagging check confirms the plan rules and both definitions match the framework, and its test rejects a value added to one but not the framework.
- The reconciler test confirms an asset with a value outside the framework is reported.
