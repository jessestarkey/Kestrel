# RS-2.1.3: XDR/SIEM-to-ITSM Integration for Incident Record Creation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RS-2.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-5 (full), in part |

## What Was Done

One incident exists under one key. The Jira Service Management record is the master for state, owner, and closure, and five platforms follow it. Enterprise Security's notable and SOAR's container carry the key and close with the record.

Defender for Cloud follows the existing state sync in the threat protection binding. Defender XDR is updated through Microsoft Graph's security incident API with status, assignee, classification, and determination.

A platform that closes its own copy first is noted on the record, which stays open. The enclave has no connection across its boundary, so its analyst copies state across by hand at each shift handover.

Items to confirm on a live system:
- That SOAR's Graph connection holds SecurityIncident.ReadWrite.All in the DoD tenant and updates an incident's status and classification, owned by the Security Team, at the first Defender XDR incident.

## Artifacts

| Artifact | Kind |
|---|---|
| [The automation register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/automation.yaml), the sync block | Real, in this repository |
| [The automation check](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/check_automation.py) and its test | Real, in this repository |
| [The threat protection binding](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/threat-protection.yaml) | Real, in this repository |
| Synchronized records across the platforms | Notional, would exist in a live system |

## How It Was Verified

- The automation check confirms Jira Service Management is the master, every platform closes with the record two-way or by a manual step, and Defender for Cloud follows the binding.
- Its test rejects a platform that closes on its own and a provider as the sync master.
