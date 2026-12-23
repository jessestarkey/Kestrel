# Delivery: The CSSP's Terms for Correlating Incident Context

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from the cyber defense service provider would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | The CSSP, through its operations center and the service agreement's KESTREL annex |
| Delivered | The CSSP's terms for receiving KESTREL's incident context and returning correlation across its other customers (notional) |
| Delivery date | DATE-PENDING |
| Received by | Security Team (ISSM) |
| Unblocks | RS-1.6.4 |

## What Was Delivered

The CSSP already receives every declared incident at declaration and pushes its advisories to KESTREL. Neither of those asks the CSSP to compare one incident with what it sees elsewhere. The ISSM therefore asked the CSSP how it accepts incident context for correlation. The CSSP agreed to accept STIX 2.1 sightings and indicators on its TAXII collection over F31, and questions on the assistance request over F11.

For each submission, the CSSP checks its other customers' telemetry and its own holdings for the same indicators and techniques. It answers on the assistance request within one business day, or within four hours for severity 1. Its answer says whether it sees the activity elsewhere, without naming the other customers. It handles what KESTREL sends as CUI and shares it onward only in sanitized form, with KESTREL's name removed, under the annex.

## What It Allows KESTREL to Build

- The CSSP entry in the reporting register's sharing section, with its channels, flows, and what each side sends (RS-1.6.4).
- IRP Section 3's paragraph on sharing during an active incident.

## Limits and Open Terms

- The CSSP's answer covers only the customers it serves, so a campaign against other programs may still go unseen.
- The response times are the CSSP's commitments under the annex, and the ISSM reviews them with the annex each year.
