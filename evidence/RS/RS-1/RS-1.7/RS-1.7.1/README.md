# RS-1.7.1: Provider Service Agreement and Responsibility Division

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-06-03, on the demo clock |
| Story | [RS-1.7](https://github.com/jessestarkey/Kestrel/issues/1225) |
| Issue | [#1226](https://github.com/jessestarkey/Kestrel/issues/1226) |
| Performed by | Security Team (ISSM) |
| Approved by | Configuration Control Board, [CCB-2027-109](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-7 (full), IR-7(2) (partial) |

## What Was Done

KESTREL's work with its CSSP now rests on a written annex to the service agreement, recorded in [the delivery record](delivery-cssp.md). The annex divides six functions between the CSSP and the Security Team: monitoring, triage, incident declaration, threat intelligence, containment, and reporting. It states who watches which events, who declares an incident, and whose direction prevails during one. The CSSP recommends declaration, and the Security Team declares and directs.

The division is recorded twice, in IRP Section 8 for responders and in `tools/cssp/agreement.yaml` for the checks. A new check holds the two to the same functions, and holds the agreement's telemetry terms to Splunk's feed. The record also names the agreement's owner, the ISSM, and its annual review.

The provider register's CSSP entry now cites the annex. The SCTM's provider portions now include IR-7, the advice and assistance the CSSP provides, so the control becomes Hybrid when the SCTM is rebuilt.

## Artifacts

| Artifact | Kind |
|---|---|
| [The CSSP agreement record](https://github.com/jessestarkey/Kestrel/blob/main/tools/cssp/agreement.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/cssp/check.py) and its test | Real, in this repository |
| [IRP, Section 8](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#8-cyber-defense-service-provider-coordination) | Real, in this repository |
| [The provider register](https://github.com/jessestarkey/Kestrel/blob/main/tools/inherited/providers.yaml) and the SCTM's provider portions | Real, in this repository |
| [The delivery record](delivery-cssp.md) | Notional |
| The countersigned annex | Notional, would exist in a live system |

## How It Was Verified

- The CSSP check confirms that the IRP table and the agreement divide the same six functions, each with both sides' parts.
- Its test rejects 16 broken records, among them a function with no KESTREL part, a missing declaration function, an IRP table missing a function, and a review that is not annual.
- The provider register check still passes with the annex cited.
