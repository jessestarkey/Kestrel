# RS-3.4.1: Malware/Attacker-Artifact Removal and Persistence Eradication

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-12-31, on the demo clock |
| Story | [RS-3.4](https://github.com/jessestarkey/Kestrel/issues/1264) |
| Issue | [#1265](https://github.com/jessestarkey/Kestrel/issues/1265) |
| Performed by | Owning teams, at the ISSM's direction |
| Approved by | Configuration Control Board, [CCB-2027-159](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-4 (partial) |

## What Was Done

The eradication register now lists 14 persistence classes, each with the platforms it applies to, the source a hunt reads, and the group whose member removes what it finds. The classes cover Windows and RHEL hosts, containers, serverless functions, Entra ID, Azure, the directory, and models. The identity footholds include added application registrations and credentials, consent grants, federation trusts, and new role assignments.

A system is rebuilt rather than cleaned when any of four criteria holds. They are administrative control, a touched boot chain or sensor, a foothold no class covers, or an unfinished hunt. Servers come back from their Packer golden image, cloud resources from their OpenTofu root, and containers from their last signed release. A control-system device is reflashed with its vendor's signed firmware, in a maintenance window or after landing, with Fleet Operations.

eradication.py writes each incident's worksheet from its scope, listing the hunts each system takes. IRP Section 5 now states the eradication gate, and an incident cannot close until persistence, rotation, and closure are all recorded.

Items to confirm on a live system:
- That each hunt's events reach Splunk as named once the waiting serverless source is configured.

## Artifacts

| Artifact | Kind |
|---|---|
| [The eradication register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/eradication.yaml), persistence and rebuild sections | Real, in this repository |
| [The worksheet](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/eradication.py) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/check_eradication.py), with [their test](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/test_eradication.py) | Real, in this repository |
| [IRP Section 5](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#5-containment-authorities), eradication | Real, in this repository |

## How It Was Verified

- The check confirms every hunt reads a source Splunk collects, every removal names a group the identity baseline defines, and every platform has a class.
- It confirms the identity footholds are hunted and the reflash runs only in a maintenance window.
- The test confirms a Windows host gets its task and service hunts and a control-system device is reflashed, and rejects broken copies.
