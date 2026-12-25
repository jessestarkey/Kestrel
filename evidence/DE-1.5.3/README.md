# DE-1.5.3: Deception Trigger Alerting and Investigation Routing

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-10-22, on the demo clock |
| Story | [DE-1.5](https://github.com/jessestarkey/Kestrel/issues/1105) |
| Issue | [#1108](https://github.com/jessestarkey/Kestrel/issues/1108) |
| Performed by | Security Team |
| Approved by | [CCB-2027-190](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-26 (full), in part |

## What Was Done

Every deception trigger now goes straight to the response. Five Splunk detections cover a canary secret read, a canary account used, a Defender for Identity honeytoken alert, a decoy host touched, and a decoy dataset touched. Each is critical, runs every five minutes, and names the decoy or canary in the finding. Each reads a source Splunk already receives, namely Key Vault's records, the Windows security log, the platform alerts, the network sensors and firewalls, and the object store's audit log.

A trigger is never scored, correlated, or aged first. The triage playbook declares the incident at once under a new declare rule, without a triage request. The severity model gains a deception event with a floor of severity 2, and confidence never lowers it. A trigger therefore pages the on-call analyst, the ISSM, and the owning team's lead at any hour. The CSSP sees each finding through forwarded telemetry and is told at declaration. IRP Section 2 now carries the deception rules and the new severity statement.

Even so, the Deception Center's own alerts, with each decoy's full session, do not yet reach Splunk, since the source register carries no source for them. The analyst exports the session record from the Deception Center into the incident's evidence folder instead.

Items to confirm on a live system:
- That a test touch of one decoy and one canary opens an incident record within ten minutes and pages the severity 2 route, recorded here.
- That the field names each detection reads match the first records each source delivers.

## Artifacts

| Artifact | Kind |
|---|---|
| [The deception detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/deception.yaml), rendered into the detections app | Real, in this repository |
| [The automation register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/automation.yaml), the deception declare rule | Real, in this repository |
| [The severity model](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/severity.yaml) and [`severity.py`](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/severity.py), the deception floor | Real, in this repository |
| [IRP Section 2](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#2-incident-classification-severity-and-escalation-triggers), deception triggers | Real, in this repository |
| A declared deception incident and its page | Notional, would exist in a live system |

## How It Was Verified

- The deception check confirms every honeytoken and decoy names a critical detection that matches it, and that the severity model carries the deception floor that confidence never lowers.
- The severity check scores the new IRP statement as severity 2, and its test scores an unconfirmed trigger as severity 2.
- The automation check confirms the rendered detections take the urgent playbook, and the Splunk render check confirms the apps match the YAML.
