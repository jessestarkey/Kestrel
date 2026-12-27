# RS-1.6.4: Cross-Organization Correlation and Incident Information Sharing

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [RS-1.6](https://github.com/jessestarkey/Kestrel/issues/1220) |
| Issue | [#1224](https://github.com/jessestarkey/Kestrel/issues/1224) |
| Performed by | Marcus Oyelaran, ISSM |
| Approved by | [CCB-2027-175](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-4(8) (full) |

## What Was Done

During an active incident, the response team now shares and correlates indicators with five outside parties, under a sharing section of the reporting register. The CSSP correlates in both directions over the existing feed and assistance flows. DoD intelligence producers supply context inbound. DC3's DIB Cybersecurity program exchanges through the performer's agreement, and partner nations exchange through the foreign disclosure officer's agreements. The component privacy office receives what concerns personal information.

The incident lead proposes each release, and the ISSM determines it on the incident record before anything leaves. Shared content is marked CUI. KESTREL host and account names, mission names and schedules, sensor and payload details, partner nation data, and personal information are stripped before release. Anything classified never leaves through this path. KESTREL joins no ISAC, since that decision belongs to the indicator sharing outcome.

The CSSP confirmed how it receives sightings and questions, answers within one business day, and handles the content as CUI, recorded as a notional delivery. The other parties' terms were already on record from earlier deliveries.

## Artifacts

| Artifact | Kind |
|---|---|
| [The reporting register, sharing section](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/reporting.yaml) | Real, in this repository |
| [IRP Section 3, Sharing during an active incident](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#3-reporting-notification-and-external-communications) | Real, in this repository |
| [The CSSP correlation delivery](delivery-cssp-correlation.md) | Notional |

## How It Was Verified

- [The reporting check](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/check_reporting.py) fails when a release is determined by anyone but the ISSM or recorded after content leaves. It also fails when the handling allows classified content or keeps personal information, or when a partner names a flow, agreement, delivery, or threat intelligence source that does not exist. It fails when a required party is missing, when KESTREL is recorded as joining an ISAC, or when the IRP paragraph is gone. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/test_check_reporting.py) breaks each rule.
