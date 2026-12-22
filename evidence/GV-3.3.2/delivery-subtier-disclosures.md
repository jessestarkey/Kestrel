# Delivery: The Tier 1 Suppliers' Sub-Tier Disclosures

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery would plausibly contain, so the activities that waited on it can be built.

| Field | Value |
|---|---|
| Party | The Tier 1 suppliers, among them the aircraft manufacturer, both payload vendors, Microsoft, Red Hat, Palo Alto Networks, and Entrust |
| Delivered | Answers to the dependency map's sub-tier questions: parent organization, country of origin, and the sources one level below each product |
| Delivery date | DATE-PENDING |
| Received by | Nadia Okafor, supply chain lead |
| Unblocks | Supply Chain Risk Assessment and Dependency Mapping (`GV-3.3`) |

## What Was Delivered

Each Tier 1 supplier answered the sub-tier questions the SCRM plan's Section 4 asks. The answers have three parts.

1. **Parents.** Each supplier named its parent organization, which showed Microsoft, Red Hat, and Palo Alto Networks each behind more than one mission-critical dependency.
2. **Origins.** Each supplier stated where its product is developed or built. No answer named a country of concern.
3. **One level down.** The fleet and payload suppliers named their firmware houses, Microsoft its Azure Government regions, and Entrust its manufacturing site for the HSMs.

## What It Allows KESTREL to Build

The supply chain lead could complete the dependency map at least one level below each direct supplier, and derive the concentrations from it.

## Limits and Open Terms

- Trellix, Acalvio, and AttackIQ did not answer the ownership question, which is finding SCRM-24.
- No supplier covers the server hardware under the KVM hosts, the staging servers, or the application hosts, which stays finding SCRM-17.
