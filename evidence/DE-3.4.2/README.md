# DE-3.4.2: Linux Time Sync

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-06-03, on the demo clock |
| Story | [DE-3.4](https://github.com/jessestarkey/Kestrel/issues/1193) |
| Issue | [#1195](https://github.com/jessestarkey/Kestrel/issues/1195) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-109](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-45 (full), SC-45(1) (full) |

## What Was Done

Every RHEL host, the Splunk servers included, now runs chrony alone against both of KESTREL's time servers. The time_sync role removes ntp, ntpsec, and systemd-timesyncd, so no host runs two clients that fight over the clock. It writes chrony's configuration from the time register, enables chronyd, and confirms that chrony lists every server as a source and has selected one.

The configuration meets the RHEL 9 STIG's time rules. maxpoll 16 compares the clock at least every 24 hours (RHEL-09-252020). The servers named are KESTREL's, disciplined by GNSS and checked against DoD's service. port 0 stops a host serving time (RHEL-09-252025), and cmdport 0 stops remote chrony commands (RHEL-09-252030).

Containers share their host's kernel clock, so coverage is counted per host. Cloud workloads take the host's time from Azure, whose Linux images use chrony with the host's PTP clock.

Items to confirm on a live system:
- That the STIG role's remediation does not rewrite chrony's server lines after this role runs.

## Artifacts

| Artifact | Kind |
|---|---|
| [The time register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/time.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_time.py) and its test | Real, in this repository |
| [The time_sync role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/time_sync), [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/set-time-sync.yml), and [its settings test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/time-sync-settings.yml) | Real, in this repository |
| Each host's `chronyc sources` output from the first run | Notional, would exist in a live system |

## How It Was Verified

- The time check requires chrony with maxpoll 16 or lower, port and cmdport 0, and every competing daemon removed.
- Its test rejects a polling interval past a day, a client that serves time, remote commands left open, and a competing daemon left in place.
- The settings test renders chrony's configuration and confirms it names both servers and no pool, peer, or allow line.
- The RHEL 9 STIG's chrony rules were read on stigviewer.com, and Microsoft Learn's time sync page for Azure Linux virtual machines.
