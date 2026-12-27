# Delivery: The Paging Service's Acknowledgment Records

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery would plausibly contain, so the activity that waited on it can be built.

| Field | Value |
|---|---|
| Party | The paging service, under contract C33 and agreement KESTREL-SVC-2027-01 |
| Delivered | Read access to KESTREL's incidents in the service's incident API, with each page's first acknowledgment time and who acknowledged it (notional) |
| Delivery date | 2029-10-15 |
| Received by | Security Team (ISSM), Marcus Oyelaran |
| Unblocks | RS-2.5.4 |

## What Was Delivered

The Security Team asked the service for the acknowledgment time of each page, so acknowledgment adherence can be measured against each severity's window. The service returned two items.

First, a read-only API credential scoped to KESTREL's account. It can list incidents and read their acknowledgment log, and it cannot send, acknowledge, or resolve a page. It is held in the security monitoring platform's vault, like the page credential.

Second, the incident API's fields. Each incident carries the deduplication key KESTREL sent, which is the incident record's key, and the first acknowledgment's time in UTC. The service confirmed it returns no field KESTREL did not send, so KC-90's limit on what a page carries also holds for what comes back.

## What It Allows KESTREL to Build

- The nightly metrics playbook, which reads each incident's acknowledgment over F29, the same path pages use, so no new flow is needed.
- The acknowledgment adherence panel of the response metrics dashboard.

## Limits and Open Terms

- The API's field names are the service's. A change to them is checked against `infra/response/metrics.py` before the playbook is changed.
- The service keeps acknowledgment logs for 13 months, so the nightly record is KESTREL's lasting copy.
