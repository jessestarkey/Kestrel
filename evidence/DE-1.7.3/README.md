# DE-1.7.3: Anomaly Alert Triage and Escalation Workflow

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DE-1.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the Platform Team and Fleet Operations |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since the SADD maps no control to this activity |

## What Was Done

The anomaly triage record now sets one workflow for every network and OT anomaly. The CSSP triages first, within 30 minutes, under its agreement's Triage function, and calls the adjudicator for the finding's scope. A Platform Team network engineer adjudicates IT anomalies. Fleet Operations' OT maintainer on shift adjudicates ground segment ones, reached through the fleet operations watch.

The record names each capture the adjudicator saves at triage, before its sensor's buffer rolls, and how long each source holds it. These are Corelight's Smart PCAP, the hub firewalls' threat captures, and the Guardian sensors' alert traces. The promotion rules are IRP Section 2's, word for word, and a promoted ground segment anomaly is contained under the fleet containment ratings. IRP Section 2 now names the record and the 30-minute triage, which the CSSP confirmed in its delivery.

Items to confirm on a live system:
- How long each sensor's capture store holds its packets, read on each live sensor.
- That Smart PCAP is licensed on the Corelight sensors, and that Guardian records a trace for each alert type.

## Artifacts

| Artifact | Kind |
|---|---|
| [The anomaly triage record](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/anomaly-triage.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/check_anomaly_triage.py), with its test | Real, in this repository |
| [The IRP, Section 2](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#2-incident-classification-severity-and-escalation-triggers), network and OT anomalies | Real, in this repository |
| [The CSSP's delivery](delivery-cssp-anomaly-triage.md) | Notional |

## How It Was Verified

- The triage check confirms every detection file exists with an adjudicator for its scope, the CSSP triages first within a stated time, and each adjudicator belongs to a performer team.
- It confirms each sensor register has its capture saved at triage, and the promotion rules match IRP Section 2 word for word.
- Its test rejects 13 broken records, among them a promotion rule that differs from the IRP and a sensor with no evidence at triage.
