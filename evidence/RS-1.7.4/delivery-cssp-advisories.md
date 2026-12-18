# Delivery: the CSSP's advisory collection and assistance interface

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from the CSSP would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | The CSSP, KESTREL's designated cyber defense service provider |
| Delivered | Access to the CSSP's TAXII 2.1 advisory collection for KESTREL, and its operations center's intake for assistance requests (notional) |
| Delivery date | DATE-PENDING |
| Received by | Security Team (ISSM), Marcus Oyelaran |
| Unblocks | RS-1.7.4 |

## What Was Delivered

The annex left the automated advisory feed and the support interface open until Phase 2. The CSSP has now delivered both. It covers three subjects.

First, the advisory collection. The CSSP publishes its KESTREL advisories as STIX 2.1 reports in a TAXII 2.1 collection on the same server that carries its indicators over F31. Each report refers to the indicators, vulnerabilities, and attack patterns it concerns. KESTREL's playbook reads the collection with a read-only credential, asking only for objects added since its last pull.

Second, assistance requests. The CSSP's operations center accepts a request from KESTREL's service desk over F11, opens a ticket of its own, and returns the ticket number and each status change.

Third, the fallback. When either side's service desk is down, the secure phone to the operations center remains the channel, as the annex already set.

## What It Allows KESTREL to Build

- The advisory playbook, the routing in `tools/cssp/advisories.py`, and the stall detection (RS-1.7.4).
- The CSSP assistance request type, linked from the incident record (RS-1.7.4).

## Limits and Open Terms

- The collection's credential is rotated each year with the annex review.
- The CSSP's ticket statuses are mapped to the request's on the live service desk.
