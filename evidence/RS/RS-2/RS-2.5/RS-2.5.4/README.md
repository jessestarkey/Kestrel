# RS-2.5.4: Incident Response Metrics Dashboard

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-10-22, on the demo clock |
| Story | [RS-2.5](https://github.com/jessestarkey/Kestrel/issues/1247) |
| Issue | [#1251](https://github.com/jessestarkey/Kestrel/issues/1251) |
| Performed by | Security Team (ISSM), Marcus Oyelaran |
| Approved by | [CCB-2027-190](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

The response metrics dashboard shows what KESTREL did with its incidents rather than the alert queue. It has three bands. The first gives mean time to detect, triage, contain, and recover by severity. The second gives open incidents by severity and by age, with the oldest ten listed. The third gives adherence to each severity's acknowledgment window and each report's deadline.

Each measure runs between two moments the incident record carries. The metrics register names each moment's field and who sets it, and its metrics match IRP Section 7's table word for word. Each night a Splunk SOAR playbook builds one record per incident with `metrics.py` and sends it to the app index. A moment the record does not yet carry leaves its measure empty rather than zero, so an open incident does not pull an average down. Exercise records are left out, so a rehearsal never moves a live measure.

Acknowledgment times come only from the paging service. Its incident API now gives KESTREL read access to each page's first acknowledgment, over the F29 path pages already use. That access is recorded as a notional delivery.

Items to confirm on a live system:
- That the Security Incidents queue carries the moment fields the metrics register names, and the report fields for each timed obligation.
- That the nightly playbook's records reach the app index and the dashboard's panels fill once the first incident closes.

## Artifacts

| Artifact | Kind |
|---|---|
| [The response metrics dashboard](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/dashboards/incident-response-metrics.yaml), rendered into the detections app | Real, in this repository |
| [The metrics register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/metrics.yaml), [`metrics.py`](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/metrics.py), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/check_metrics.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/test_metrics.py) | Real, in this repository |
| [IRP Section 7](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#7-response-performance-metrics-and-continuous-improvement), how each measure is taken | Real, in this repository |
| [The paging service's acknowledgment records](delivery-paging-acknowledgments.md) | Notional delivery |
| The populated dashboard | Notional, would exist in a live system |

## How It Was Verified

- The metrics check confirms the register and IRP Section 7 list the same metrics, each timed metric runs between moments the record carries, and every timed reporting obligation has a report field.
- It confirms every dashboard panel reads only the metrics records, and every metric has a panel.
- The test measures a closed incident, an open one, an unacknowledged page past its window, a severity that pages no one, and a late AO report, and it rejects seven broken copies.
- The views check confirms the dashboard reads only defined indexes.
