# Delivery: CSSP triage terms for network and OT anomalies

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from KESTREL's cyber defense service provider would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | The cyber defense service provider (CSSP), under its service agreement with KESTREL |
| Delivered | An update to the agreement's KESTREL annex setting the CSSP's first triage of network and OT anomalies, and its call roster for KESTREL's adjudicators (notional) |
| Delivery date | DATE-PENDING |
| Received by | The ISSM, Marcus Oyelaran |
| Unblocks | DE-1.7.3 |

## What Was Delivered

The CSSP confirmed three terms in the annex. First, it triages each network or OT anomaly finding within 30 minutes of the finding reaching its analysts, around the clock. Second, its analyst calls the adjudicator for the finding's scope, the Platform Team's network engineer for IT and Fleet Operations' shift for the ground segment, through the triage request and the paths the anomaly triage record names. Third, it recommends promotion to an incident under IRP Section 2's rules, while the Security Team declares.

The CSSP's analysts work only from Splunk, so the CSSP does not collect captures from the sensors itself. The adjudicator saves each capture at triage.

## What It Allows KESTREL to Build

- The anomaly triage record, `infra/response/anomaly-triage.yaml`, with the CSSP's first triage and its time (DE-1.7.3).
- IRP Section 2's network and OT anomaly rule, which now states the 30-minute triage.

## Limits and Open Terms

- The ground segment detections carry findings only once the fleet's sensors report in Phase 3, so the CSSP's ground segment triage is exercised on the bench until then.
- The 30-minute term covers the CSSP's first look. It does not bound how long adjudication takes, which the promotion rules govern.
