# Delivery: The service scope of the provider's SOC 2 Type 2 report

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from the IL5 cloud provider would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | The IL5 cloud provider, through its Service Trust Portal and account team |
| Delivered | The current SOC 2 Type 2 report for Microsoft Azure, with the appendix that lists the services in its scope (notional) |
| Delivery date | DATE-PENDING |
| Received by | Security Team (ISSM) |
| Unblocks | AI-8.3.3 |

## What Was Delivered

The provider's public compliance pages name Azure as the SOC 2 report's scope but list no services. The ISSM therefore asked for the in-scope service list, which the provider publishes in an appendix of its compliance offerings document. The appendix lists Azure OpenAI among the services in the report's scope. The report's auditor opinion carries no exception that names the model-serving service.

## What It Allows KESTREL to Build

- The SOC 2 line of the posture review in `tools/ai/vendor-risk.yaml` moves from pending to covering the product (AI-8.3.3).

## Limits and Open Terms

- A SOC 2 report covers a period that has already ended, so each year's review reads the newest report and its bridge letter.
- If a later report drops the service from scope, the posture review records a lapse as a finding against AIV-01.
