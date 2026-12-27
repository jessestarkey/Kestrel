# AI-8.3.2: Vendor Model API Credential Management and Rotation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-29, on the demo clock |
| Story | [AI-8.3](https://github.com/jessestarkey/Kestrel/issues/882) |
| Issue | [#884](https://github.com/jessestarkey/Kestrel/issues/884) |
| Performed by | Platform Team, with the ISSO |
| Approved by | Configuration Control Board, [CCB-2027-139](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-5(6) (partial), IA-5(7) (partial) |

## What Was Done

No model API key exists for KESTREL to vault or rotate. Key access is disabled on the Azure OpenAI account, and each calling workload authenticates with its own Entra identity. The non-person credential register denies the key, the IL5 initiative's kestrel-ai-local-auth-disabled policy denies an account that would accept one, and the plan rule refuses it before apply.

The register records the rule that would apply if key access were ever enabled: a vaulted secret under the rotator at 90 days, rotated at once on suspected exposure. That change would go to the Configuration Control Board first.

## Artifacts

| Artifact | Kind |
|---|---|
| [The vendor API register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/vendor-apis.yaml) | Real, in this repository |
| [The non-person credential register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/npe-governance.yaml) | Real, in this repository |
| [The local authentication policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/definitions/kestrel-ai-local-auth-disabled.json) | Real, in this repository |

## How It Was Verified

- The vendor API check fails key access enabled, a credential register that no longer denies the key, and a missing policy definition. It also fails a plan rule that allows keys, and any vault secret named like a model API key. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check_vendor_apis.py) proves each.
