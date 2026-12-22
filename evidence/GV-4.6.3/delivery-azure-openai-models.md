# Delivery: The Cloud Provider's Model Version and Retirement Statement

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery would plausibly contain, so the activities that waited on it can be built.

| Field | Value |
|---|---|
| Party | Microsoft, as the IL5 cloud provider for Azure OpenAI in Azure Government |
| Delivered | A statement of the models and versions behind KESTREL's deployments, their retirement dates, and the status of the abuse monitoring exemption |
| Delivery date | DATE-PENDING |
| Received by | Ingrid Solberg, ML lead, with Marcus Oyelaran, ISSM |
| Unblocks | AI/ML Vendor/Model Risk Assessment (`GV-4.6`) |

## What Was Delivered

Microsoft answered the review board's questions about the two models KESTREL reaches through its Azure OpenAI account. The statement has three parts.

1. **Models and versions.** The account serves gpt-4o at version 2024-11-20 and text-embedding-ada-002 at version 2, each on a production and a Dev/Test deployment with automatic upgrade turned off.
2. **Retirement.** Each version's published retirement date, and the notice Microsoft gives before it. A deployment that opts out of upgrades stops answering once its version retires.
3. **Data handling.** The abuse monitoring exemption granted to KESTREL's subscription is in force, so prompts and responses are not stored for review. The statement repeats that Microsoft attests nothing about either model's training corpus.

## What It Allows KESTREL to Build

The ML Team could register both models in the application inventory at the versions their deployments pin. The review board could record the provider's retirement schedule as a compensating control for one finding, and the undisclosed corpus as a residual to route for acceptance.

## Limits and Open Terms

- The corpus statement leaves finding AIVF-001 open until the Risk Acceptance Process decides it.
- The exemption is a grant Microsoft can withdraw, so the ISSM confirms it in writing each year under the vendor API terms.
