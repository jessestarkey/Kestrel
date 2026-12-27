# DI-3.4.1: Cloud Platform Services Secure Baselines

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-27, on the demo clock |
| Story | [DI-3.4](https://github.com/jessestarkey/Kestrel/issues/237) |
| Issue | [#238](https://github.com/jessestarkey/Kestrel/issues/238) |
| Performed by | Platform Team, with the ML Team for the foundation model deployments |
| Approved by | Configuration Control Board, [CCB-2027-098](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-2 (partial), CM-7 (partial) |

## What Was Done

Azure Policy already denied public access and key authentication on several services, but nothing showed which settings made up each managed service's baseline. Nor did anything show whether every service had one. A platform baseline file now defines one baseline per class of managed service, sixteen in all, keyed by Azure resource type. Each covers network, authentication, encryption, and logging, and a class adds least functionality where it has features to turn off. Each area names the Azure Policy definitions that hold it, or the OpenTofu setting and Conftest rule where no definition fits.

Writing the baselines found gaps, and eleven new definitions close them. Each mirrors a Microsoft built-in, named by its GUID in the definition's metadata, while KESTREL sets the effect.
- **Shared keys.** They are denied on Event Hubs, Service Bus, and AI Search.
- **Public access.** It is denied on Service Bus, Machine Learning workspaces, and App Service and function apps.
- **Registries.** Admin accounts and anonymous pull are denied on container registries.
- **Web apps.** Plain HTTP is denied on App Service and function apps. Apps with FTP left on, or with remote debugging left on, are reported.

They join the IL5 secure configuration initiative, so every spoke inherits them. Conftest rules check the same settings in each OpenTofu plan, with eleven new OPA tests.

Each Azure OpenAI deployment's baseline adds provider-side prompt logging off. Microsoft grants that as an approval, modified abuse monitoring, rather than a setting. The baseline therefore names the approval as its evidence, its verification through the account's `ContentLogging` capability, and a yearly review. Microsoft no longer grants it for models released from 2027-01-15, so the baseline records that cut-off.

A check ties every managed service in the integration register to one baseline. It also confirms every named definition is in an initiative assigned at the management group and evaluates the class's provider. Its test proves that 10 broken copies of the file are rejected.

Items to confirm on a live system:
- That each of the eleven built-ins, and the aliases the definitions use, are available in Azure Government. Microsoft's index lists no Azure Government DoD IL5 initiative to confirm it from.
- That Microsoft has approved modified abuse monitoring for each subscription holding a deployment, and that `ContentLogging` reads false.
- That the PostgreSQL and MySQL flexible server public access aliases exist, so their network settings can move from Conftest to Azure Policy.

## Artifacts

| Artifact | Kind |
|---|---|
| [The platform baselines](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/platform-baselines.yaml), with [their check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/check_platform_baselines.py) and its test | Real, in this repository |
| The eleven new definitions in [`infra/policy/azure/definitions`](https://github.com/jessestarkey/Kestrel/tree/main/infra/policy/azure/definitions), in the [IL5 secure configuration initiative](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/initiatives/kestrel-il5-secure-configuration.json) | Real, in this repository |
| [The Conftest rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/opa/secure_config.rego), with their tests | Real, in this repository |
| Microsoft's modified abuse monitoring approval | Notional |

## How It Was Verified

The policy definition check accepts all 58 definitions and their initiatives, and the OPA tests pass. The built-ins' display names, GUIDs, and aliases were read from the Azure/azure-policy repository's built-in definitions. The abuse monitoring terms were read from Microsoft Learn's Azure OpenAI data privacy and abuse monitoring pages.
