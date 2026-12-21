# Delivery: Upstream Flood Protection at the Access Points

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from DISA would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | DISA, under the BCAP connection approval |
| Delivered | Confirmation that the internet access points and the Boundary Cloud Access Point absorb volumetric and protocol floods toward KESTREL's registered addresses (notional) |
| Delivery date | DATE-PENDING |
| Received by | ISSM Marcus Oyelaran |
| Unblocks | NE-2.5.1 |

## What Was Delivered

DISA confirmed that its internet access points filter and absorb volumetric and protocol floods before traffic reaches DISN's path to the cloud hub. The confirmation covers every address KESTREL has registered. DISA also named the channel for asking it to act during an attack, which the CSSP uses.

## What It Allows KESTREL to Build

- Inheriting upstream flood protection instead of deploying an Azure DDoS Network Protection plan, since KESTREL holds no public IP address in Azure (NE-2.5.1).
- Starting the response to an outside flood with DISA and the CSSP, as the detection for floods from outside directs (NE-2.5.3).

## Limits and Open Terms

- DISA's protection covers floods aimed at registered addresses, so a request flood below its thresholds still reaches the edge, which the WAF ceilings handle.
- KESTREL sees no mitigation records from DISA, only the hubs' own flood events.
