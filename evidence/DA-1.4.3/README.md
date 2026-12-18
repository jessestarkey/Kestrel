# DA-1.4.3: Threat Finding Investigation Workflow

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DA-1.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the Data Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since the outcome declines IR-4 and this activity covers triage and handoff only |

## What Was Done

The investigation workflow for data service findings is now defined in three places that a check holds together. The register's `investigation` section, the DMP's Section 2, and a new paragraph in the IRP's Section 2 each state it.

The CSSP triages each finding, and the store's data owner joins the investigation. The register names the owner of every watched store, since only the owner can say whether an account had a business reason to read the data. Before a finding closes, the triage analyst collects four items into its record:

1. The finding and its drilldown records, exported to the evidence store at triage, before the platform's own logs age out.
2. The identity's sign-in records and its role and bucket policy grants at the time.
3. The store's audit records for the identity across the finding's window and the 7 days before it.
4. The data owner's statement of whether the access had a business reason.

A finding closes as explained, as a false positive, or as an incident. It escalates into the IRP's process in four cases. The owner finds no business reason, data left a zone outside its release paths, a request crossed the vendor split and was admitted, or the identity is suspected stolen. A false positive goes back to the Security Team to tune the detection or its threshold.

## Artifacts

| Artifact | Kind |
|---|---|
| [The register's investigation section and data owners](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/threat-detection.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/check_threat_detection.py) | Real, in this repository |
| [IRP, Section 2, Incident Classification, Severity, and Escalation Triggers](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#2-incident-classification-severity-and-escalation-triggers) | Real, in this repository |
| [DMP, Section 2, Provenance and Anomaly Detection](https://github.com/jessestarkey/Kestrel/wiki/Data-Management-Plan#2-provenance-and-anomaly-detection) | Real, in this repository |
| Each finding's investigation record | Notional, would exist in a live system |

## How It Was Verified

- The register check confirms the workflow names its triage team, the data owner, at least three evidence items, and its escalation triggers, and that the IRP states the workflow and lists every trigger.
- Its test proves an investigation the data owner does not join, and an escalation trigger the IRP does not list, are rejected.
