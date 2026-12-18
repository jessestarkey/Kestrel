# DA-1.4.1: Threat Detection Tool Deployment for Data Services

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DA-1.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4 (partial), SI-4(2) (partial) |

## What Was Done

Every spoke subscription now enables Defender for Storage, Defender for SQL, and Defender for open-source relational databases. Each plan bills only for the resources a subscription holds, so a new store is watched from its first write. Microsoft lists each plan as generally available in Azure Government. Its sensitive data threat detection is not available there, so the storage plan runs without that extension. Their alerts leave through the continuous export already set for Key Vault, and a new Splunk detection raises each one.

A register now names what watches each of the 23 stores in the discovery scope. Eight cloud stores are watched by a Defender plan and their own logs. The four data lake zones are watched by StorageGRID access analytics, since no native service reaches them. The report index and the agent tool data have no Defender plan, so their logs are the record. The other stores hold no mission data, and each names the outcome that watches it. Findings go to Splunk, so they correlate with identity and network events.

However, StorageGRID's audit logs reach Splunk only once the grid is built, so the data lake analytics have nothing to read until then. A detection raises any zone whose audit records stop for a day.

Items to confirm on a live system:
- Each spoke subscription shows the three plans enabled, owned by the Platform Team (Tier 0 administrators), by 2028-11-30.
- StorageGRID's audit messages carry the fields the searches read, checked against the first records once the grid is built, owned by the Security Team, by 2028-12-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The spoke's Defender plans](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/spoke/defender.tf) and [the spoke tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/spoke/tests/spoke.tftest.hcl) | Real, in this repository |
| [The data service threat detection register](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/threat-detection.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/check_threat_detection.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/test_check_threat_detection.py) | Real, in this repository |
| [The data access detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/data-access.yaml) | Real, in this repository |
| [DMP, Section 2, Provenance and Anomaly Detection](https://github.com/jessestarkey/Kestrel/wiki/Data-Management-Plan#2-provenance-and-anomaly-detection) | Real, in this repository |
| The plans in each subscription and their alerts | Notional, would exist in a live system |

## How It Was Verified

- The spoke tests confirm the three plans are on at the Standard tier, and Defender for Storage runs per storage account without extensions.
- The register check confirms every store in the discovery scope has an entry, every plan is one the spokes enable, every named detection exists, and every watched store names its data owner. Its test proves twelve broken registers are rejected.
- Microsoft's support matrix confirms the three plans are generally available in Azure Government and the sensitive data extension is not.
