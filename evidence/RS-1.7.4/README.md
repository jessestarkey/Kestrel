# RS-1.7.4: Automated Provider Advisory and Assistance Access

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RS-1.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (ISSM) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-7(1) (partial), SI-5(1) (full) |

## What Was Done

CSSP advisories now reach KESTREL's incident records with no one copying them across, and a responder asks the CSSP for help from the incident record. The work has two halves.

The push half is the advisory feed. A Splunk SOAR playbook pulls the CSSP's TAXII 2.1 advisory collection over F31 every 15 minutes, asking only for objects added since its last successful pull. Each STIX 2.1 report is one advisory. The routing code matches each advisory's indicators, CVEs, and ATT&CK techniques against every open incident record. A match becomes an internal comment on each incident it matches. An advisory that matches nothing, or is malformed, goes to the CSSP Advisories queue, which the on-call analyst triages each business day. Each pull writes its result to Splunk, and a new detection raises a High finding after two hours without a successful pull.

The pull half is the assistance request. A responder opens a CSSP assistance request from the incident record, which links it, and Jira Service Management sends it to the CSSP's operations center over F11. The CSSP's ticket number and each status change come back onto the request. The secure phone remains the fallback when the service desk is down.

The CSSP agreement record now carries both halves, and the CSSP check holds them to the stall detection. IRP Section 8 describes them. KESTREL has no isolated enclave the feed cannot reach, so no scheduled transfer is needed.

Two vendor details were verified against their specifications. TAXII 2.1's Get Objects endpoint accepts the `added_after` parameter, and a STIX 2.1 report requires `name`, `published`, and `object_refs`, which the routing code checks. Jira Service Management's REST API documents creating a request with its service desk, request type, and field values. Its comment endpoint was confirmed only from the reference's summary, so it is confirmed on the live service desk.

## Artifacts

| Artifact | Kind |
|---|---|
| [The CSSP agreement record's advisories and assistance terms](https://github.com/jessestarkey/Kestrel/blob/main/tools/cssp/agreement.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/cssp/check.py) | Real, in this repository |
| [The advisory routing](https://github.com/jessestarkey/Kestrel/blob/main/tools/cssp/advisories.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/cssp/test_advisories.py) | Real, in this repository |
| [The CSSP advisory feed stall detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/cssp-feed.yaml) | Real, in this repository |
| [IRP Section 8](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#8-cyber-defense-service-provider-coordination) | Real, in this repository |
| [The CSSP's advisory collection and ticketing interface](delivery-cssp-advisories.md) | Notional |
| The Splunk SOAR advisory playbook and the assistance request type | Notional, would exist in a live system |

## How It Was Verified

- The CSSP check confirms advisories arrive as STIX over TAXII on F31, are pulled more often than their stall alert, land on incident records with the rest queued, and that the stall detection exists with the same threshold.
- The routing test confirms an indicator match lands on its incident only, a CVE and technique match names both reasons, and an unmatched or malformed advisory goes to the queue, with none dropped.
- The Splunk render and its check pass with the new detection.
