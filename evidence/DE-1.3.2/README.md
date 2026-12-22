# DE-1.3.2: Unified XDR Platform Deployment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DE-1.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4(16) (partial) |

## What Was Done

KESTREL's XDR is Microsoft Defender XDR, the platform the SIP selects, so no new product was added. Defender XDR receives Defender for Endpoint, Defender for Identity, and Entra ID Protection alerts, and joins them into incidents. Its alerts reach Splunk through the platform alerts source, with each incident's ID.

Two engines now correlate. A detection raises a Defender XDR incident that joins alerts from two or more products. Enterprise Security raises one finding when an entity draws findings from two security domains in a day, and the SOAR grouping adds the finding to the entity's open incident. The response half of the XDR stays with Extended Detection and Response (XDR).

## Artifacts

| Artifact | Kind |
|---|---|
| [The correlation register](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/correlation.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/check_correlation.py), with its test | Real, in this repository |
| [The correlation detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/correlation.yaml) | Real, in this repository |
| [The endpoint response baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/response.yaml), XDR sources | Real, in this repository |
| [CMP Section 11](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#11-traffic-inspection-tuning) | Real, in this repository |

## How It Was Verified

- The check confirms each engine is a product the SIP selects for this outcome, and that Defender XDR receives only the products the endpoint response baseline sends it.
- Its test rejects an engine the SIP does not select, and an engine whose detection does not exist.
