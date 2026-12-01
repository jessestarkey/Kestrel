# NE-2.1.2: Public Network Access Disablement

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-06-15, on the demo clock |
| Story | [NE-2.1](https://github.com/jessestarkey/Kestrel/issues/365) |
| Issue | [#367](https://github.com/jessestarkey/Kestrel/issues/367) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | SC-7(4) (partial) |

## What Was Done

Azure Policy denies public network access for storage, Key Vault, SQL, Azure AI services, container registries, and AI Search, so a private endpoint is each service’s only way in. The four new definitions join the IL5 secure configuration initiative.

The plan rules refuse the same settings before a change applies. A plan that omits the setting is now treated as public, since Azure defaults these services to public access.

## Artifacts

| Artifact | Kind |
|---|---|
| [The public network policy definitions](https://github.com/jessestarkey/Kestrel/tree/main/infra/policy/azure/definitions) and [the plan rule](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/opa/secure_config.rego), with [its tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/opa/plan_test.rego) | Real, in this repository |
| [Decision CCB-2027-010](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |

## How It Was Verified

- Twenty plan rule tests pass, including one each for SQL, Azure AI services, a registry, AI Search, and an omitted setting. The policy check confirms every definition and the initiative are consistent. The checks and tests run in the Validate infrastructure workflow.
