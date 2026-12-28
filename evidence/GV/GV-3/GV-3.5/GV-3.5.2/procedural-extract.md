# KESTREL Supply Chain Procedures: Extract for Procurement, Receiving, and Logistics Staff

> **Notional system.** KESTREL is fictional. This page stands in for the procedural extract the supply chain lead distributes with the approved Supply Chain Risk Management Plan (SCRM).

| Field | Value |
|---|---|
| Extracted from | KESTREL SCRM, the version the Configuration Control Board approves under [CCB-2027-146](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Owner | Supply chain lead |
| Issued to | Procurement staff, the Platform Team's receiving staff, Fleet Operations' logistics and receiving staff, and the ML Team |
| Classification / Handling | Notional, Unclassified |

This extract tells staff outside the security organization what to do when they buy, receive, return, or dispose of KESTREL components. It leaves out the plan's supplier findings, tiers, and concentrations, which stay on restricted pages. When this extract and the plan disagree, the plan governs, and the supply chain lead issues a corrected extract.

## 1. Buying

- Buy aircraft, stations, and payloads only from their manufacturers, and spares and repairs only through the aircraft manufacturer's depot exchange.
- Buy data center hardware, HSMs, and security keys only from the manufacturer or an authorized reseller. A reseller must show the manufacturer's current authorization, and its end date is recorded with the order.
- A part from any other channel needs the SCRM team's approval before the order is placed. Ask the supply chain lead.
- Before any award, the contracting officer confirms the contract carries the clause sets its kinds require. The kinds are base, software, hardware, cloud, service, CUI, development, identity, personnel, and specific.

## 2. Receiving

Inspect every hardware item when it arrives, and again when it returns from vendor service, repair, or travel. Inspect it before it enters service and before its packaging is discarded. Check four things:

1. Packaging and tamper seals are intact and match the manufacturer's.
2. Markings and labels match the manufacturer's reference images.
3. Serial and lot numbers match the order and the manufacturer's records.
4. Weight, finish, and connectors match a known-good unit.

Record the result against the item in Jira Service Management Assets. Firmware is installed only after its signature, or its published hash where it is unsigned, has been verified.

## 3. A suspect part

Quarantine it at once, and never install it. Tell the supply chain lead the same day, who reports it to its source, to GIDEP, to the contracting officer, and to the ISSM. Keep it as evidence until the report closes. It is never returned for credit.

## 4. Disposal

| Component | Method |
|---|---|
| Drives and storage modules | Purged on site with Blancco to NIST SP 800-88, verified, then shredded |
| HSMs and datalink crypto modules | Zeroized on site, then destroyed through the manufacturer's process |
| Aircraft avionics and station boards | Keys zeroized and storage wiped, then physically destroyed |

Record each disposal in Jira Service Management Assets with its method and a certificate of destruction.
