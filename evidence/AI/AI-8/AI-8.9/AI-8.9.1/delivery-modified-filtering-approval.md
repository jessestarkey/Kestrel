# Delivery: Approval of Modified Content Filtering for Azure OpenAI

> **Notional.** KESTREL is fictional. This record is the ML Team lead's note of an approval notice a live program would file. No application number, case number, or notice text is real, and the notice itself is not reproduced.

| Field | Value |
|---|---|
| Party | The IL5 cloud provider, Microsoft, through its Azure Government request form for modified content filtering |
| Delivered | Notice that KESTREL's application for modified content filtering was approved for its Azure Government subscriptions (notional) |
| Delivery date | 2030-02-20 |
| Received by | Ingrid Solberg, ML Team lead, with Jordan Ellery, PMO ISSE, who owns the provider register's item |
| Unblocks | AI-8.9.1 and AI-8.9.2, and the provider register's item `content-filtering` |

## What Was Delivered

The PMO ISSE applied through Microsoft's Azure Government form for modified content filtering, which the Azure OpenAI content filter guide names for Azure Government customers. The application named the ML Prod and ML Dev/Test subscriptions, the accounts `oai-kestrel-ml-prod` and `oai-kestrel-ml-devtest`, and the chat deployments `gpt-4o-ml-prod` and `gpt-4o-ml-devtest`. It asked for one change: the violence category set to annotate only, on prompts and on completions, for two use cases.

The two use cases are the analyst assistant (AIUC-004) and the mission-planning agent (AIUC-005). Both read finished ISR reports, which describe strikes, weapons, damage, and casualties as a matter of course. Microsoft's default filter blocks violence at medium severity, and in stage it refused a share of ordinary report questions that KESTREL's own filter had no reason to refuse (Notional).

The notice received from Microsoft approves the application for the named subscriptions. The ML Team lead filed it with the provider register's item, and the PMO ISSE recorded the item as confirmed.

## What Microsoft's Documentation Says the Approval Permits

The approval matters only for what Microsoft's documentation reserves to approved customers. The ML Team lead checked the content filter pages on Microsoft Learn before the configuration was written. The points below are what those pages state, and nothing more is relied on.

- Without approval, every customer may set each harm category's threshold to low, medium, or high, on prompts and on completions. Raising the violence threshold to high alone would therefore have needed no approval.
- Approval is required to set a completion filter to "No filters" or to "Annotate only". Annotate only runs the classifier and returns its annotations in the API response, but does not filter the content.
- The four configurable harm categories are hate, sexual, violence, and self-harm, at safe, low, medium, and high severity. Content at safe is not configurable.
- A configuration is created on the resource and associated with one or more deployments. A request may name a different configuration in the `x-policy-id` header, which overrides the deployment's own for that call, except for image input.
- Prompt Shields for direct attacks, and protected material detection for text and code, are on by default and stay on in both of KESTREL's configurations.

The approval also does not lift Microsoft's default in any other category. Microsoft's Limited Access terms add that modified content filtering is offered only to customers managed by a Microsoft account team or under an eligible program, which the Azure Government subscriptions are under KESTREL's enterprise agreement (Notional).

## What It Allows KESTREL to Build

- The ISR configuration `kestrel-isr` on both accounts, identical to the standard configuration except for violence set to annotate only on prompts and completions (`infra/landing-zone/content-filters`).
- The AI gateway's choice of configuration by caller, which sends `kestrel-isr` only for the analyst assistant's and the mission-planning agent's principals, and `kestrel-standard` for every other caller.
- The output guard's own reading of the violence annotations for those two callers, so a high-severity answer is still flagged for its mission lead's review.

## Limits and Open Terms

- The approval covers the subscriptions and the change the application named. A new use case on the ISR configuration, a new category, or a looser setting needs a new application, and the content filter register's check refuses one the approval does not name.
- The documentation pages describe Foundry (classic). That KESTREL's accounts honor the `x-policy-id` header in Azure Government is to be confirmed on the live deployments before the ISR use cases move to the new configuration.
- Microsoft's pages do not state whether embedding deployments are filtered. The register leaves them on the deployment's default configuration, and this is also to be confirmed on the live accounts.
