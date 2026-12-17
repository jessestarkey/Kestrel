# DE-2.5.3: Linux System Log Gathering

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-06-30, on the demo clock |
| Story | [DE-2.5](https://github.com/jessestarkey/Kestrel/issues/1157) |
| Issue | [#1160](https://github.com/jessestarkey/Kestrel/issues/1160) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-117](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-12 (partial) |

## What Was Done

Every RHEL server now sends its audit log, its authentication log, and its system and cron logs to Splunk. The `linux-hosts` source in the [source register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml) names the inputs and the RHEL host groups. It leaves out the issuing authorities, which run the HSM client but are Windows hosts.

The STIG's audit rules, which the hardening baseline applies, record privileged commands, identity file changes, sign-ins, permission changes, and kernel module loads. The [audit rules role](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/linux_audit_rules/defaults/main.yml) adds KESTREL's own rules, each under its own key. They watch the Defender for Endpoint configuration and binaries, the forwarder's configuration, the time source, the crypto policy, and the SSH settings. The role compiles the rules and loads them where the loaded set is not yet immutable. A hardened host takes a changed set at its next reboot. The role then fails a host whose compiled rules lack any key the detections depend on.

The rule set lives beside the hardening baseline in code, so removing a rule is a reviewed merge request. The role runs in the RHEL image and through the [host audit playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/set-host-audit.yml). The indexers and heavy forwarders read the same logs through their own Splunk instance.

## Artifacts

| Artifact | Kind |
|---|---|
| [The audit rules role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/linux_audit_rules) and [the host audit playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/set-host-audit.yml) | Real, in this repository |
| [The source register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml) and [the rendered Linux host app](https://github.com/jessestarkey/Kestrel/tree/main/infra/splunk/apps/kestrel_uf_linux-hosts) | Real, in this repository |
| [The host logging settings test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/host-logging-settings.yml) | Real, in this repository |
| [The host logging detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/host-logging.yaml) | Real, in this repository |
| [CMP, Section 13, Detection and Alert Data Retention](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#13-detection-and-alert-data-retention) | Real, in this repository |
| Each host's loaded rule set and its first audit records in Splunk | Notional, would exist in a live system |

## How It Was Verified

- The Splunk check confirms every RHEL group receives the audit, authentication, and system logs, and no Windows host receives Linux inputs. It confirms every audit key a detection reads is one the role writes.
- The check's test proves a register sending Linux inputs to the issuing authorities is rejected, along with a host source naming no operating system.
- The host logging settings test confirms each KESTREL rule writes its own key, never one the STIG uses. ansible-lint passes on the role.
