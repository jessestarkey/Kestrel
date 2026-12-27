# DE-3.2.3: External Forwarding

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-06-03, on the demo clock |
| Story | [DE-3.2](https://github.com/jessestarkey/Kestrel/issues/1184) |
| Issue | [#1187](https://github.com/jessestarkey/Kestrel/issues/1187) |
| Performed by | Security Team (Logging Administrators) |
| Approved by | Configuration Control Board, [CCB-2027-109](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-4(1) (full) |

## What Was Done

Every index is now off-loaded to a system outside KESTREL. The CSSP is KESTREL's one external destination, and every indexer forwards every index to it under the service agreement's annex. The forward is built under Telemetry and Sensor Delivery to the Provider, and this activity sets its retention terms.

The annex states that the CSSP keeps what it receives for 12 months. KESTREL counts no outside copy toward its own retention, because a copy KESTREL cannot restore or verify cannot prove the record exists. The platform settings record both terms, and the checks hold the agreement and the feed to them. A forward to any other destination, such as a mission partner's archive, is added only after its owner confirms in writing how long it keeps what it receives (CMP Section 13).

## Artifacts

| Artifact | Kind |
|---|---|
| [The Splunk platform settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/platform.yaml), `cssp_telemetry`, and the rendered `kestrel_cssp_telemetry` app | Real, in this repository |
| [The CSSP agreement record](https://github.com/jessestarkey/Kestrel/blob/main/tools/cssp/agreement.yaml) and its check | Real, in this repository |
| [CMP, Section 13](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#13-detection-and-alert-data-retention) | Real, in this repository |
| [The CSSP delivery record](../../../../RS/RS-1/RS-1.7/RS-1.7.1/delivery-cssp.md) | Notional |

## How It Was Verified

- The Splunk check fails a CSSP copy counted toward AU-11, and its test rejects one.
- The CSSP check fails an agreement whose retention differs from the feed's, and its test rejects one.
