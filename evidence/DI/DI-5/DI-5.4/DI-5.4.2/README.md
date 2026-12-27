# DI-5.4.2: Endpoint File Integrity Monitoring (FIM)

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-07, on the demo clock |
| Story | [DI-5.4](https://github.com/jessestarkey/Kestrel/issues/293) |
| Issue | [#295](https://github.com/jessestarkey/Kestrel/issues/295) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | SI-7(1) (partial), SI-7(2) (partial), SI-7(5) (partial), SI-7(7) (partial) |

## What Was Done

File integrity monitoring watches the 13 Tier 0 and CyberArk hosts: the domain controllers, the privileged access workstations, CyberArk's web access server and both vaults, and the HSM clients. Defender for Cloud's monitoring needs Azure Arc, which KESTREL does not use in Phase 1, so each host watches its own files.

The RHEL HSM clients run AIDE, with the nShield software added to its default rules, and a daily check that reports to the journal. The Windows hosts audit every write, deletion, and permission or owner change on the driver store, local policy, the directory database, the domain's policies, and CyberArk's install folders. The universal forwarders carry both to Splunk.

Three Splunk detections alert on a change on either platform and on an HSM client that stops reporting. An analyst matches each change to a change record before closing it, and an unexplained change goes to the IRP.

## Artifacts

| Artifact | Kind |
|---|---|
| [The file_integrity role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/file_integrity) and [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/watch-file-integrity.yml) | Real, in this repository |
| [The endpoint integrity detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/endpoint-integrity.yaml) | Real, in this repository |
| [The endpoint coverage baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/coverage.yaml) | Real, in this repository |
| Each host's AIDE baseline and its first daily report in Splunk | Notional, would exist in a live system |

## How It Was Verified

- The endpoint coverage check fails if a Tier 0 class has no file integrity monitoring, or if the playbook reaches different hosts than the Tier 0 classes hold.
- It fails if the role stops watching the directory database, CyberArk, or the nShield software.
- The Splunk check confirms each detection has a routed severity, an allowed security domain, a schedule, and a drilldown. ansible-lint passes on both new roles.
