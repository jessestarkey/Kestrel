# RS-1.6.3: Vendor and Supply Chain Incident-Handling Coordination

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RS-1.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (ISSM) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-4(10) (full) |

## What Was Done

When a vendor's product is the entry vector or is otherwise involved, the ISSM now opens a vendor coordination record linked to the incident record. The record names the supplier by its ID in the supplier register, so the vendor's tier and findings follow the incident.

The procedure has six steps. They confirm the supplier and read the disclosure rules, agree the joint investigation's scope, and exchange indicators through the support agreement. They then agree a dated eradication or patch commitment, record each exchange, and close the record once Exploited-Vulnerability Closure Verification confirms the fix. The vendor's conduct becomes a finding in the supplier register, and a missed date goes to the contracting officer and the program manager.

The performer, whose laptops are a supply chain entry point, confirmed that it shares DC3's analysis of its incidents with the ISSM where the analysis concerns KESTREL. No coordination record exists yet, since no vendor has been involved in an incident.

## Artifacts

| Artifact | Kind |
|---|---|
| [The reporting register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/reporting.yaml), vendor coordination section | Real, in this repository |
| [IRP Section 3](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#3-reporting-notification-and-external-communications), working with a vendor | Real, in this repository |
| [The performer's DC3 reporting and DIB Cybersecurity program sharing](../RS-1.6.1/delivery-performer-dc3.md) | Notional |
| The Vendor incident coordination request type in Jira Service Management | Notional, would exist in a live system |

## How It Was Verified

- The reporting check confirms the steps reach closure verification and the supplier register, the record carries a committed date, and every record names a known supplier and an incident record.
- Its test rejects coordination that never verifies the fix and a record with no committed date.
