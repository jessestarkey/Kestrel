# DE-2.5.2: Windows Security Event Collection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-06-30, on the demo clock |
| Story | [DE-2.5](https://github.com/jessestarkey/Kestrel/issues/1157) |
| Issue | [#1159](https://github.com/jessestarkey/Kestrel/issues/1159) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-117](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-12 (partial) |

## What Was Done

Every Windows server and privileged access workstation now sends its Security, System, Application, PowerShell operational, and Defender Antivirus operational logs to Splunk, as XML events. The `windows-hosts` source in the [source register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml) names the inputs and the nine Windows host groups. The renderer writes them into one forwarder app the deployment server gives those hosts.

The audit policy is the deliverable. The [Windows audit policy role](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/windows_audit_policy/defaults/main.yml) sets each advanced audit subcategory the Windows Server STIG requires, with success and failure where the STIG asks for both. It covers logon, privilege use, account and group management, policy change, removable storage, and object access. It also turns on three settings the defaults omit.

- Process creation events carry the full command line.
- PowerShell script block logging records each block a host runs.
- Subcategory settings override the legacy category policy, so a stray category setting cannot silence them.

The SADD suggests scoping script block logging to likely targets. KESTREL turns it on for every Windows host instead, because the Windows Server STIG requires it on every host. CMP Section 13 records that scope. The domain controllers keep their own, stricter policy from Authentication Event Logging, and the Splunk check confirms it stays a superset of this one. The role runs in the Windows Server image and through the [host audit playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/set-host-audit.yml) on every existing host.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Windows audit policy role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/windows_audit_policy) and [the host audit playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/set-host-audit.yml) | Real, in this repository |
| [The source register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml) and [the rendered Windows host app](https://github.com/jessestarkey/Kestrel/tree/main/infra/splunk/apps/kestrel_uf_windows-hosts) | Real, in this repository |
| [The host logging settings test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/host-logging-settings.yml) | Real, in this repository |
| [The cleared audit log detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/host-logging.yaml) | Real, in this repository |
| [CMP, Section 13, Detection and Alert Data Retention](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#13-detection-and-alert-data-retention) | Real, in this repository |
| Each host's applied audit policy and its first Security events in Splunk | Notional, would exist in a live system |

## How It Was Verified

- The Splunk check confirms every Windows host group receives the Security, PowerShell, and Defender logs, and that the audit policy sets every subcategory the detections read.
- The check confirms the domain controllers' policy covers every subcategory of the host policy, and the host audit playbook reaches every Windows group. Its test proves a source missing the PowerShell log is rejected.
- The host logging settings test confirms the subcategories that need success and failure carry both, and that command line and script block logging are on.
